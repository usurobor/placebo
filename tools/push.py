#!/usr/bin/env python3
"""Effects: push HEAD to origin, letting the pre-push hook repair a red main: the one command for workflows and agents instead of `git push`.

Pushes again after the hook committed a fix (or a failed attempt), twice at most; still red: the failing test and the attempts go to origin as failed/<ET date>-<test>.
Exit 0: pushed. 2: two fix rounds were not enough, the last line names the branch, main is untouched. Other: refused or failed, with the tests named above.
"""
import datetime, os, pathlib, re, subprocess, sys, zoneinfo

def git(*a: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *a], capture_output=True, text=True)

def main() -> int:
    head, tried = git("rev-parse", "HEAD").stdout.strip(), False
    red = pathlib.Path(git("rev-parse", "--git-path", "placebo-red").stdout.strip())
    red.unlink(missing_ok=True)
    for left in (2, 1, 0):
        rc = subprocess.run(["git", "push", "origin", "HEAD"], env={**os.environ, "PLACEBO_FIXES": str(left)}).returncode      # env: the environment is a dictionary by nature
        now = git("rev-parse", "HEAD").stdout.strip()
        if rc == 0 or now == head:
            break
        head, tried = now, True
    if rc == 0 or not (tried and red.exists()):
        return rc
    m = re.search(r"^FAIL (\w+)", red.read_text(), re.M)
    base = f"failed/{datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')):%Y-%m-%d}-{(m.group(1) if m else 'tests').removeprefix('test_')[:40]}"
    branch, n = base, 1
    while git("ls-remote", "--exit-code", "--heads", "origin", branch).returncode == 0:
        n += 1
        branch = f"{base}-{n}"
    if subprocess.run(["git", "push", "origin", f"HEAD:refs/heads/{branch}"]).returncode:
        return 1
    print(f"{'::error::' if os.environ.get('GITHUB_ACTIONS') else ''}Tests still fail after two fix rounds; main is untouched; the failing test and the attempts are on branch {branch}")
    return 2

if __name__ == "__main__":
    sys.exit(main())
