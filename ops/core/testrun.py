"""Running the tests on a copy of the repository with some files replaced: the effect a code check is given, so that the check itself stays pure."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
from typing import Callable

from ops.core.shapes import Shape
from ops.core.tree import FileText


class Outcome(Shape):
    code: int
    text: str


TestRunner = Callable[[tuple[FileText, ...]], Outcome]


def runner_in(root: pathlib.Path) -> TestRunner:
    """A test runner for the repository at `root`: it copies the repository, writes the given files over the copy, runs `python3 tools/test_tools.py` there."""
    def run(changed: tuple[FileText, ...]) -> Outcome:
        with tempfile.TemporaryDirectory() as tmp:
            copy = pathlib.Path(tmp) / "repo"
            shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", ".mypy_cache"))
            for f in changed:
                (copy / f.path).parent.mkdir(parents=True, exist_ok=True)
                (copy / f.path).write_text(f.text)
            r = subprocess.run([sys.executable, "tools/test_tools.py"], cwd=copy, capture_output=True, text=True)
            return Outcome(code=r.returncode, text=r.stdout + r.stderr)
    return run
