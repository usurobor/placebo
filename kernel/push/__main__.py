"""Effects: python3 -m kernel.push: the pre-push hook, reading git's input on stdin."""
import sys

from kernel.push.hook import hook

sys.exit(hook(sys.stdin.read()))
