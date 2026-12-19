"""Effects: python3 -m ops.core.push: the pre-push hook, reading git's input on stdin."""
import sys

from ops.core.push.hook import hook

sys.exit(hook(sys.stdin.read()))
