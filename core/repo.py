"""Effects: the repository as a value, and publishing a result: write the files and commit them. The run's record is committed once, at the end, by `execution.end`."""
from pathlib import Path

from core import execution
from core.shape import Shape
from core.tree import FileText as FileText, Tree as Tree      # defined in a Shapes module so that pure legacy code can import them
from infra import fs, git

MAX_CHARS = 2_000_000


class Published(Shape):
    sha: str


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


def publish(files: tuple[FileText, ...], message: str) -> Published | Failed:
    """Write the files (empty text removes one), stage exactly those paths and commit them. Does not touch the run's record and does not push; `execution.end` does both.
    A failure is returned, not noted: whoever ends the run reports it, once."""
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
    execution.note(execution.PublishedEntry(paths=paths))
    return Published(sha=committed.sha)
