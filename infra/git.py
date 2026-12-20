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


def said(f: Failed) -> str:
    """What git said, from both of its streams."""
    return " ".join(s for s in (f.stderr.strip(), f.stdout.strip()) if s) or f"git exited with {f.code}"


def head(root: pathlib.Path, short: bool = False) -> str | Failed:
    r = call(root, "rev-parse", *(("--short",) if short else ()), "HEAD")
    return r if isinstance(r, Failed) else r.stdout.strip()


def tracked(root: pathlib.Path) -> tuple[str, ...] | Failed:
    r = call(root, "ls-files", "-z")
    return r if isinstance(r, Failed) else tuple(sorted(p for p in r.stdout.split("\0") if p))


def add(root: pathlib.Path, paths: tuple[str, ...]) -> Done | Failed:
    r = call(root, "add", "--", *paths)
    return r if isinstance(r, Failed) else Done()


def unstage(root: pathlib.Path, paths: tuple[str, ...]) -> Done | Failed:
    """Take the paths out of the index; the files on disk stay as they are."""
    r = call(root, "reset", "-q", "--", *paths)
    return r if isinstance(r, Failed) else Done()


def restore(root: pathlib.Path, paths: tuple[str, ...]) -> Done | Failed:
    """Make the files at the paths, which git tracks, as the current commit has them."""
    r = call(root, "checkout", "--", *paths)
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


def pull_rebase(root: pathlib.Path, remote: str) -> Done | Failed:
    """Put our commits on top of the remote's branch of the same name. A rebase that stops is aborted, so the repository is as it was."""
    branch = call(root, "rev-parse", "--abbrev-ref", "HEAD")
    if isinstance(branch, Failed):
        return branch
    r = call(root, "pull", "--rebase", "--autostash", remote, branch.stdout.strip())
    if isinstance(r, Failed):
        call(root, "rebase", "--abort")      # nothing to abort when the pull failed before it began; that refusal is of no interest
        return r
    return Done()
