"""Effects: the facts of the current run, and its record, one JSON line per entry, written whole to disk after each."""
import contextvars
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

from pydantic import Field, TypeAdapter

from core import commit
from core.shape import Shape
from infra import claude, fs, git

__all__ = ["Execution", "RECORD", "commit_record", "fail", "start"]

class Execution(Shape):
    id: str
    name: str      # a label from the caller, the operation's name; this module attaches no meaning to it
    root: str      # the repository folder
    folder: str      # relative to root: where this run's record goes
    request: str = ""


def _now() -> datetime:
    return datetime.now(timezone.utc)


class _Entry(Shape):
    at: datetime = Field(default_factory=_now)


class _StartedEntry(_Entry):
    kind: Literal["started"] = "started"
    name: str
    request: str


class CalledEntry(_Entry):
    kind: Literal["called"] = "called"
    receipt: claude.Receipt
    attempt: int


class RejectedEntry(_Entry):
    kind: Literal["rejected"] = "rejected"
    reason: str


class AcceptedEntry(_Entry):
    kind: Literal["accepted"] = "accepted"


class CommittedEntry(_Entry):
    kind: Literal["committed"] = "committed"
    paths: tuple[str, ...]


class _PublishedEntry(CommittedEntry):
    """The kind this entry had before it was renamed: records already stored carry it, so it is still read. Nothing writes it."""
    kind: Literal["published"] = "published"      # type: ignore[assignment]


class _FailedEntry(_Entry):
    kind: Literal["failed"] = "failed"
    reason: str


_AnyEntry = _StartedEntry | CalledEntry | RejectedEntry | AcceptedEntry | CommittedEntry | _PublishedEntry | _FailedEntry
_ENTRY: TypeAdapter[_AnyEntry] = TypeAdapter(Annotated[_AnyEntry, Field(discriminator="kind")])
RECORD = "record.jsonl"
_SUBJECT_NOTHING = "a run that committed nothing, record only"
_SUBJECT_COMMITTED = "the record of a run that committed its result"

_current: contextvars.ContextVar[Execution | None] = contextvars.ContextVar("execution", default=None)


def start(name: str, root: str, runs: str, request: str = "") -> Execution:
    """Begin a run: its id is the time in New York and six random hex characters, so two runs in one second never share a folder."""
    stamp = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M%S")
    id = f"{stamp}-{secrets.token_hex(3)}"
    ex = Execution(id=id, name=name, root=root, folder=f"{runs}/{id}", request=request)
    _current.set(ex)
    note(_StartedEntry(name=name, request=request))
    return ex


def current() -> Execution:
    ex = _current.get()
    if ex is None:
        raise LookupError("no execution is current: call `start` first")
    return ex


def _record_path(ex: Execution) -> Path:
    return Path(ex.root) / ex.folder / RECORD


def _text_of_record(ex: Execution) -> str:
    text = fs.read(_record_path(ex))
    return text if isinstance(text, str) else ""


def note(entry: _AnyEntry) -> None:
    """Append one entry. The file is rewritten whole (a temporary file, then a rename), so it is complete on disk after every entry."""
    ex = current()
    fs.write(_record_path(ex), _text_of_record(ex) + entry.model_dump_json() + "\n")


def _entries() -> tuple[_AnyEntry, ...]:
    return tuple(_ENTRY.validate_json(line) for line in _text_of_record(current()).splitlines())


def git_said(f: git.Failed) -> str:
    """What git said, from both of its streams."""
    return " ".join(s for s in (f.stderr.strip(), f.stdout.strip()) if s) or f"git exited with {f.code}"


def fail(reason: str) -> None:
    """Write the failure of the run into its record."""
    note(_FailedEntry(reason=reason))


def commit_record() -> None:
    """Commit the record folder as one commit of its own. Call it once, last: nothing is written to the record after its commit, because a committed record may not change (the pre-push hook refuses it).
    A commit that cannot be made is noted in the record, which is then not committed and may still be written."""
    ex = current()
    root = Path(ex.root)
    committed = any(isinstance(e, CommittedEntry) for e in _entries())      # also true of an old `published` entry
    try:
        message = commit.render(commit.Commit(type="chore", scope=ex.name, subject=_SUBJECT_COMMITTED if committed else _SUBJECT_NOTHING))
    except ValueError as e:
        return note(_FailedEntry(reason=f"the record's commit message cannot be made: {e}"))
    for step, result in (("add", lambda: git.add(root, (ex.folder,))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return note(_FailedEntry(reason=f"git {step} of the record failed: {git_said(done)}"))      # not committed: the record may still be written
