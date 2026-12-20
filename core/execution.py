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


class Execution(Shape):
    id: str
    name: str      # a label from the caller, the operation's name; this module attaches no meaning to it
    root: str      # the repository folder
    folder: str      # relative to root: where this run's record goes
    request: str = ""
    push_to: str | None = None      # a git remote; None: nothing is pushed


def now() -> datetime:
    return datetime.now(timezone.utc)


class Entry(Shape):
    at: datetime = Field(default_factory=now)


class StartedEntry(Entry):
    kind: Literal["started"] = "started"
    name: str
    request: str


class CalledEntry(Entry):
    kind: Literal["called"] = "called"
    receipt: claude.Receipt
    attempt: int


class RejectedEntry(Entry):
    kind: Literal["rejected"] = "rejected"
    reason: str


class AcceptedEntry(Entry):
    kind: Literal["accepted"] = "accepted"


class CommittedEntry(Entry):
    kind: Literal["committed"] = "committed"
    paths: tuple[str, ...]


class PublishedEntry(CommittedEntry):
    """The kind this entry had before it was renamed: records already stored carry it, so it is still read. Nothing writes it."""
    kind: Literal["published"] = "published"      # type: ignore[assignment]


class FailedEntry(Entry):
    kind: Literal["failed"] = "failed"
    reason: str


AnyEntry = StartedEntry | CalledEntry | RejectedEntry | AcceptedEntry | CommittedEntry | PublishedEntry | FailedEntry
ENTRY: TypeAdapter[AnyEntry] = TypeAdapter(Annotated[AnyEntry, Field(discriminator="kind")])
RECORD = "record.jsonl"
SUBJECT_NOTHING = "a run that committed nothing, record only"
SUBJECT_COMMITTED = "the record of a run that committed its result"

_current: contextvars.ContextVar[Execution | None] = contextvars.ContextVar("execution", default=None)


def start(name: str, root: str, runs: str, request: str = "", push_to: str | None = None) -> Execution:
    """Begin a run: its id is the time in New York and six random hex characters, so two runs in one second never share a folder."""
    stamp = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M%S")
    id = f"{stamp}-{secrets.token_hex(3)}"
    ex = Execution(id=id, name=name, root=root, folder=f"{runs}/{id}", request=request, push_to=push_to)
    _current.set(ex)
    note(StartedEntry(name=name, request=request))
    return ex


def current() -> Execution:
    ex = _current.get()
    if ex is None:
        raise LookupError("no execution is current: call `start` first")
    return ex


def record_path(ex: Execution) -> Path:
    return Path(ex.root) / ex.folder / RECORD


def text_of_record(ex: Execution) -> str:
    text = fs.read(record_path(ex))
    return text if isinstance(text, str) else ""


def note(entry: AnyEntry) -> None:
    """Append one entry. The file is rewritten whole (a temporary file, then a rename), so it is complete on disk after every entry."""
    ex = current()
    fs.write(record_path(ex), text_of_record(ex) + entry.model_dump_json() + "\n")


def entries() -> tuple[AnyEntry, ...]:
    return tuple(ENTRY.validate_json(line) for line in text_of_record(current()).splitlines())


def git_said(f: git.Failed) -> str:
    """What git said, from both of its streams."""
    return " ".join(s for s in (f.stderr.strip(), f.stdout.strip()) if s) or f"git exited with {f.code}"


def close(error: str | None = None) -> None:
    """Called once by whoever started the run. Notes the error, if any. When the run has a remote, commits the record folder as one commit of its own; it never pushes (that is `repo.push`).
    Nothing is written to the record after its commit: a committed record may not change (the pre-push hook refuses it). The run stays current, so that `repo.push` can read its remote."""
    ex = current()
    if error is not None:
        note(FailedEntry(reason=error))
    if ex.push_to is None:
        return
    root = Path(ex.root)
    committed = any(isinstance(e, CommittedEntry) for e in entries())      # also true of an old `published` entry
    try:
        message = commit.render(commit.Commit(type="chore", scope=ex.name, subject=SUBJECT_COMMITTED if committed else SUBJECT_NOTHING))
    except ValueError as e:
        return note(FailedEntry(reason=f"the record's commit message cannot be made: {e}"))
    for step, result in (("add", lambda: git.add(root, (ex.folder,))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return note(FailedEntry(reason=f"git {step} of the record failed: {git_said(done)}"))      # not committed: the record may still be written
