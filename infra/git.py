"""Effects: the `git` command, one call each."""
import pathlib
import subprocess

from pydantic import BaseModel, ConfigDict


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)


class Failed(Frozen):
    code: int      # -1: git could not be started
    stderr: str
    stdout: str = ""      # git says some refusals (nothing to commit) on its standard output


class Done(Frozen):
    pass


class Committed(Frozen):
    sha: str


def call(root: pathlib.Path, *args: str) -> subprocess.CompletedProcess[str] | Failed:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    except OSError as e:
        return Failed(code=-1, stderr=str(e))
    return r if r.returncode == 0 else Failed(code=r.returncode, stderr=r.stderr, stdout=r.stdout)


def head(root: pathlib.Path) -> str | Failed:
    r = call(root, "rev-parse", "HEAD")
    return r if isinstance(r, Failed) else r.stdout.strip()


def tracked(root: pathlib.Path) -> tuple[str, ...] | Failed:
    r = call(root, "ls-files", "-z")
    return r if isinstance(r, Failed) else tuple(sorted(p for p in r.stdout.split("\0") if p))


def add(root: pathlib.Path, paths: tuple[str, ...]) -> Done | Failed:
    r = call(root, "add", "--", *paths)
    return r if isinstance(r, Failed) else Done()


def commit(root: pathlib.Path, message: str) -> Committed | Failed:
    r = call(root, "commit", "-m", message)
    if isinstance(r, Failed):
        return r
    sha = head(root)
    return sha if isinstance(sha, Failed) else Committed(sha=sha)


def push(root: pathlib.Path, remote: str, ref: str) -> Done | Failed:
    r = call(root, "push", remote, ref)
    return r if isinstance(r, Failed) else Done()
