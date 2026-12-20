"""Effects: the repository's files as a run uses them: read them as a value, write a change, put a change back. Offered to no operation: an operation is given the files and returns its change, and `execution` does the rest."""
from pathlib import Path

from core.tree import FileText, Tree
from infra import fs, git

__all__: list[str] = []
_MAX_CHARS = 2_000_000


def read(root: Path) -> Tree:
    """The files git tracks under `root`. A file that is missing, not text or over 2,000,000 characters is left out."""
    paths = git.tracked(root)
    if isinstance(paths, git.Failed):
        raise RuntimeError(f"git could not list the files of {root}: {git.said(paths)}")
    texts = ((p, fs.read(root / p)) for p in paths)
    return Tree(files=tuple(FileText(path=p, text=t) for p, t in texts if isinstance(t, str) and len(t) <= _MAX_CHARS))


def head(root: Path) -> str:
    """The short hash of the current commit of `root`."""
    sha = git.head(root, short=True)
    if isinstance(sha, git.Failed):
        raise RuntimeError(f"git could not name the current commit of {root}: {git.said(sha)}")
    return sha


def write(root: Path, files: tuple[FileText, ...]) -> None:
    """Write the files; one of empty text is removed."""
    for f in files:
        if f.text:
            fs.write(root / f.path, f.text)
        else:
            fs.remove(root / f.path)


def put_back(root: Path, paths: tuple[str, ...]) -> str | None:
    """After the paths were unstaged: restore the ones git tracks from the commit, and remove the others (a file the change made). None when done, else what went wrong."""
    tracked = git.tracked(root)
    if isinstance(tracked, git.Failed):
        return f"git could not list the files: {git.said(tracked)}"
    held = tuple(p for p in paths if p in tracked)
    for p in paths:
        if p not in held:
            fs.remove(root / p)
    restored = git.restore(root, held) if held else git.Done()
    return f"git could not restore {', '.join(held)}: {git.said(restored)}" if isinstance(restored, git.Failed) else None
