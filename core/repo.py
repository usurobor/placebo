"""Effects: the repository as a value, committing a result (write the files, commit them) and pushing the run's commits. The run's record is committed once, at the end, by `execution.commit_record`."""
from pathlib import Path

from core import execution
from core.shape import Shape
from core.tree import FileText as FileText, Tree as Tree      # defined in a Shapes module so that pure legacy code can import them
from infra import fs, git

__all__ = ["Committed", "Failed", "FileText", "Pushed", "Tree", "commit", "head", "push", "read"]
_MAX_CHARS = 2_000_000


class Committed(Shape):
    sha: str


class Pushed(Shape):
    """The push was accepted by the remote."""


class Failed(Shape):
    reason: str


def read() -> Tree:
    """The files git tracks under the current run's root. A file that is missing, not text or over 2,000,000 characters is left out."""
    root = Path(execution.current().root)
    paths = git.tracked(root)
    if isinstance(paths, git.Failed):
        raise RuntimeError(f"git could not list the files of {root}: {execution.git_said(paths)}")
    texts = ((p, fs.read(root / p)) for p in paths)
    return Tree(files=tuple(FileText(path=p, text=t) for p, t in texts if isinstance(t, str) and len(t) <= _MAX_CHARS))


def head() -> str:
    """The short hash of the current commit of the run's root."""
    root = Path(execution.current().root)
    sha = git.head(root, short=True)
    if isinstance(sha, git.Failed):
        raise RuntimeError(f"git could not name the current commit of {root}: {execution.git_said(sha)}")
    return sha


def commit(files: tuple[FileText, ...], message: str) -> Committed | Failed:
    """Write the files (empty text removes one), stage exactly those paths and commit them. Does not touch the run's record and does not push; `execution.commit_record` commits the record and `push` pushes.
    A failure is returned, not noted: whoever closes the run reports it, once."""
    root = Path(execution.current().root)
    for f in files:
        if f.text:
            fs.write(root / f.path, f.text)
        else:
            fs.remove(root / f.path)
    paths = tuple(f.path for f in files)
    added = git.add(root, paths)
    if isinstance(added, git.Failed):
        return Failed(reason=f"git add failed: {execution.git_said(added)}")
    committed = git.commit(root, message)
    if isinstance(committed, git.Failed):
        return Failed(reason=f"git commit failed: {execution.git_said(committed)}")
    execution.note(execution.CommittedEntry(paths=paths))
    return Committed(sha=committed.sha)


def push(remote: str) -> Pushed | Failed:
    """Push HEAD to the remote, which carries every commit of the run. A push the remote refuses is rebased once and tried again.
    A failure is returned, never raised, and not noted: the record is already committed and may not change."""
    root = Path(execution.current().root)
    first = git.push(root, remote, "HEAD")
    if isinstance(first, git.Done):
        return Pushed()
    rebased = git.pull_rebase(root, remote)
    if isinstance(rebased, git.Failed):
        return Failed(reason=f"git push was refused ({execution.git_said(first)}) and the rebase failed: {execution.git_said(rebased)}")
    again = git.push(root, remote, "HEAD")
    if isinstance(again, git.Failed):
        return Failed(reason=f"git push was refused again after a rebase: {execution.git_said(again)}")
    return Pushed()
