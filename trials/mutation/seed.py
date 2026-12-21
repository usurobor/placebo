"""A pytest plugin for the mutation run only. mutmut runs the tests in a copy of the code under `mutants/`; the integration tests copy the repository's tracked files with `git ls-files` from there.
So the copy is made a repository of its own (`git init` inside `mutants/`, which is a folder of the job's checkout) holding the tracked files it lacks. Nothing here touches the checkout's own repository."""
import pathlib
import shutil
import subprocess


def pytest_configure(config: object) -> None:
    here = pathlib.Path.cwd()
    if here.name != "mutants" or (here / ".git").exists():
        return
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=here.parent, capture_output=True, text=True, check=True).stdout.split("\0")
    for p in tracked:
        src, dst = here.parent / p, here / p
        if p and not dst.exists() and src.is_file() and not p.startswith(("trials/", "legacy/", "tools/")):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=here, check=True)
    subprocess.run(["git", "add", "-A"], cwd=here, check=True)
