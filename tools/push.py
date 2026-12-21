#!/usr/bin/env python3
"""Effects: push HEAD to origin; the pre-push hook judges a push to main. The one command for workflows and agents instead of `git push`."""
import subprocess
import sys


def push() -> int:
    """Push HEAD to origin; the exit code of git."""
    return subprocess.run(["git", "push", "origin", "HEAD"], check=False).returncode


if __name__ == "__main__":
    sys.exit(push())
