#!/usr/bin/env python3
"""Effects: push HEAD to origin and let the pre-push hook repair a red main: the one command for workflows and agents instead of `git push`. The loop is ops/core/push/retry.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from ops.core.push.retry import main      # noqa: E402

sys.exit(main())
