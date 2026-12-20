"""Effects: the repository as a value, committing a result (write the files, commit them) and pushing the run's commits. The run's record is committed once, at the end, by `execution.close`."""
from pathlib import Path

from core import execution
from core.shape import Shape
from core.tree import FileText as FileText, Tree as Tree      # defined in a Shapes module so that pure legacy code can import them
from infra import fs, git

MAX_CHARS = 2_000_000


class Committed(Shape):
    sha: str


class Pushed(Shape):
    pushed: bool      # False: the run has no remote, nothing was pushed


class Failed(Shape):
    reason: str


def read() -> Tree:
    """The files git tracks under the current run's root. A file that is missing, not text or over 2,000,000 characters is left out."""
    root = Path(execution.current().root)
    paths = git.tracked(root)
    if isinstance(paths, git.Failed):
        raise RuntimeError(f"git could not list the files of {root}: {execution.git_said(paths)}")
    texts = ((p, fs.read(root / p)) for p in paths)
    return Tree(files=tuple(FileText(path=p, text=t) for p, t in texts if isinstance(t, str) and len(t) <= MAX_CHARS))


def head() -> str:
    """The short hash of the current commit of the run's root."""
    root = Path(execution.current().root)
    sha = git.head(root, short=True)
    if isinstance(sha, git.Failed):
        raise RuntimeError(f"git could not name the current commit of {root}: {execution.git_said(sha)}")
    return sha


def commit(files: tuple[FileText, ...], message: str) -> Committed | Failed:
    """Write the files (empty text removes one), stage exactly those paths and commit them. Does not touch the run's record and does not push; `execution.close` commits the record and `push` pushes.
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


def push() -> Pushed | Failed:
    """Push HEAD to the run's remote, which carries every commit of the run. A push the remote refuses is rebased once and tried again. Without a remote nothing happens.
    A failure is returned, never raised, and not noted: the record is already committed and may not change."""
    ex = execution.current()
    if ex.push_to is None:
        return Pushed(pushed=False)
    root = Path(ex.root)
    first = git.push(root, ex.push_to, "HEAD")
    if isinstance(first, git.Done):
        return Pushed(pushed=True)
    rebased = git.pull_rebase(root, ex.push_to)
    if isinstance(rebased, git.Failed):
        return Failed(reason=f"git push was refused ({execution.git_said(first)}) and the rebase failed: {execution.git_said(rebased)}")
    again = git.push(root, ex.push_to, "HEAD")
    if isinstance(again, git.Failed):
        return Failed(reason=f"git push was refused again after a rebase: {execution.git_said(again)}")
    return Pushed(pushed=True)
