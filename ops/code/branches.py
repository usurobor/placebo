"""Pure: which `failed/` branches are resolved. A branch is resolved when the failing test it was opened for is, by name, a test on main."""
import re

from ops.core.shapes import Shape


class Branch(Shape):
    name: str
    test: str | None      # the first failing test named in the message of the branch's last commit


def failing_test(message: str) -> str | None:
    """The first `FAIL <test>` line of a commit message; the hook writes one per failing test. The branch name cannot be used: tools/push.py cuts it at 40 characters and numbers repeats."""
    m = re.search(r"^FAIL (\w+)", message, re.M)
    return m.group(1) if m else None


def resolved(branches: tuple[Branch, ...], main_tests: frozenset[str]) -> tuple[Branch, ...]:
    return tuple(b for b in branches if b.test in main_tests)
