import pathlib
import subprocess

import pytest

from core import _execution as execution


@pytest.fixture(autouse=True)
def no_execution_is_current() -> None:
    execution._current.set(None)


def make_repo(folder: pathlib.Path, files: dict[str, str] | None = None) -> pathlib.Path:
    """A real git repository with one commit, so that a run can read its files and its head."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in (files or {"README.md": "hello\n"}).items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("add", "-A"), ("commit", "-q", "-m", "chore: start")):
        subprocess.run(["git", *a], cwd=folder, check=True, capture_output=True)
    return folder
