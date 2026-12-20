"""Effects: the repository as a value, and landing a result whole: write the files, commit them with the run's record, push."""
from pathlib import Path

from core import execution
from core.shape import Shape
from core.tree import FileText as FileText, Tree as Tree      # defined in a Shapes module so that pure legacy code can import them
from infra import fs, git

MAX_CHARS = 2_000_000


class Published(Shape):
    sha: str
    pushed: bool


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


def fail(reason: str) -> Failed:
    execution.note(execution.FailedEntry(reason=reason))
    return Failed(reason=reason)


def publish(files: tuple[FileText, ...], message: str) -> Published | Failed:
    """Write the files (empty text removes one), commit them with the run's record folder, and push when the run has a remote."""
    ex = execution.current()
    root = Path(ex.root)
    for f in files:
        if f.text:
            fs.write(root / f.path, f.text)
        else:
            fs.remove(root / f.path)
    paths = tuple(f.path for f in files)
    execution.note(execution.PublishedEntry(paths=paths))
    added = git.add(root, (*paths, ex.folder))
    if isinstance(added, git.Failed):
        return fail(f"git add failed: {execution.git_said(added)}")
    committed = git.commit(root, message)
    if isinstance(committed, git.Failed):
        return fail(f"git commit failed: {execution.git_said(committed)}")
    if ex.push_to is None:
        return Published(sha=committed.sha, pushed=False)
    pushed = git.push(root, ex.push_to, "HEAD")
    sha = committed.sha
    if isinstance(pushed, git.Failed):
        rebased = git.pull_rebase(root, ex.push_to)
        if isinstance(rebased, git.Failed):
            return fail(f"git push was refused ({execution.git_said(pushed)}), and the rebase failed: {execution.git_said(rebased)}")
        pushed = git.push(root, ex.push_to, "HEAD")
        if isinstance(pushed, git.Failed):
            return fail(f"git push was refused again after a rebase: {execution.git_said(pushed)}")
        head = git.head(root)      # the rebase made a new commit of ours
        sha = head if isinstance(head, str) else sha
    return Published(sha=sha, pushed=True)
