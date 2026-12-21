"""Effects: what the repository holds that a commit message may name, and where the schema began."""
import pathlib
import subprocess

from core import trail
from kernel.commit.rules import Known

AREAS = ("hooks", "docs", "inbox", "core", "kernel", "legacy", "infra", "base", "tests")
NOT_AN_OPERATION = ("shared",)      # a folder of ops/ that holds code two operations need: it is no scope
MARKER = "kernel/commit/MARKER"      # the hash of the commit that introduced the schema; earlier history is not held to it
LOG = "--format=%h%x00%B%x01"


def known(root: pathlib.Path) -> Known:
    words = root / "TRAIL.md"
    return Known(properties=trail.properties(words.read_text()) if words.exists() else frozenset(),
                 scopes=frozenset(p.parent.name for p in (root / "ops").glob("*/__init__.py") if p.parent.name not in NOT_AN_OPERATION) | frozenset(AREAS),
                 trials=frozenset(p.parent.name for p in (root / "trials").glob("*/trial.yaml")) | frozenset(p.parent.name for p in (root / "trials").glob("*/run.py")))


def since(root: pathlib.Path) -> str:
    """The marker as a git range start (`<hash>..`), or "" when this clone does not hold it (a shallow clone, or a sandbox)."""
    path = root / MARKER
    sha = path.read_text().strip() if path.exists() else ""
    return f"{sha}.." if sha and subprocess.run(["git", "-C", str(root), "cat-file", "-e", sha], capture_output=True, check=False).returncode == 0 else ""
