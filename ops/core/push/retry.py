"""Effects: push HEAD to origin, letting the pre-push hook repair a red main (the loop of tools/push.py).

Pushes again after the hook committed a fix (or a failed attempt), as many times as there are attempts (ops/core/attempts.py); still red: the failing test and the attempts go to origin as failed/<ET date>-<test>,
whose last commit says what failed, how many attempts were made and the branch. That branch stands until someone clears it, and no fix is tried again for the same test while it does.
Exit 0: pushed. 2: the attempts were not enough, the last line names the branch, main is untouched. Other: refused or failed, with the tests named above.
"""
import datetime, os, pathlib, re, subprocess, sys, zoneinfo

from ops.core import attempts
from ops.core.attempts import halt_line
from ops.core.commit.pure import render
from ops.core.commit.shapes import Commit
from ops.core.push.pure import failed_slug

def git(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *a], capture_output=True, text=True)

def rounds() -> tuple[int, ...]:
    """The fixes each push may still make: the first push all of them, the last none."""
    return tuple(range(attempts.ATTEMPTS, -1, -1))

def main() -> int:
    head, tried = git("rev-parse", "HEAD").stdout.strip(), False
    red = pathlib.Path(git("rev-parse", "--git-path", "placebo-red").stdout.strip())
    red.unlink(missing_ok=True)
    for left in rounds():
        rc = subprocess.run(["git", "push", "origin", "HEAD"], env={**os.environ, "PLACEBO_FIXES": str(left)}).returncode      # env: the environment is a dictionary by nature
        now = git("rev-parse", "HEAD").stdout.strip()
        if rc == 0 or now == head:
            break
        head, tried = now, True
    if rc == 0 or not (tried and red.exists()):
        return rc
    m = re.search(r"^FAIL (\w+)", red.read_text(), re.M)
    test = m.group(1) if m else "tests"
    branch = f"failed/{datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')):%Y-%m-%d}-{failed_slug(test)}"
    line = halt_line(f"the test {test}", attempts.ATTEMPTS, branch)
    held = git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", render(Commit(type="chore", scope="hooks", subject="halted: the fix attempts are used up", body=f"{line}\n\nFAIL {test} - still failing after the last attempt"))).stdout.strip()
    if subprocess.run(["git", "push", "origin", f"{held}:refs/heads/{branch}"]).returncode:
        return 1
    print(f"{'::error::' if os.environ.get('GITHUB_ACTIONS') else ''}{line}; main is untouched")
    return 2
