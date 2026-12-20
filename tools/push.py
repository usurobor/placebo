#!/usr/bin/env python3
"""Effects: push HEAD to origin; the pre-push hook judges a push to main. The one command for workflows and agents instead of `git push`."""
import subprocess
import sys

sys.exit(subprocess.run(["git", "push", "origin", "HEAD"]).returncode)
