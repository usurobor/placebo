"""Effects: the life of a run as a state machine, and the facts of the current run with its record, one JSON line per entry, written whole to disk after each."""
import contextvars
import enum
import secrets
import traceback
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

from pydantic import Field, TypeAdapter

from core import commit
from core.shape import Shape
from infra import claude, fs, git

__all__ = ["Environment", "Execution", "Outcome", "RECORD", "State", "git_said", "run"]


class Environment(Shape):
    """What a kernel establishes before a run, and all it knows of it. `operations` is the folder under `root` that holds the operations: core derives where a run's record goes from it and the operation's name."""
    root: str      # the repository folder
    remote: str | None      # where the run pushes; None: nothing is pushed
    request: str      # the text that asked for the run
    operations: str = "ops"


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
_state: contextvars.ContextVar["State | None"] = contextvars.ContextVar("execution_state", default=None)


def current() -> Execution:
    ex = _current.get()
    if ex is None:
        raise LookupError("no execution is current: a run must begin first")
    return ex


def _record_path(ex: Execution) -> Path:
    return Path(ex.root) / ex.folder / RECORD


def _text_of_record(ex: Execution) -> str:
    text = fs.read(_record_path(ex))
    return text if isinstance(text, str) else ""


def note(entry: _AnyEntry) -> None:
    """Append one entry, while the run is RUNNING. In any other state the record is closed and this raises."""
    ex = current()
    state = _state.get()
    if state is not State.RUNNING:
        raise RuntimeError(f"run {ex.id} cannot write to its record: it is {state.name if state else 'not begun'}, and only a RUNNING run writes (the failed entry is written by the move into FAILED)")
    _append(entry)


def _append(entry: _AnyEntry) -> None:
    """The file is rewritten whole (a temporary file, then a rename), so it is complete on disk after every entry."""
    ex = current()
    fs.write(_record_path(ex), _text_of_record(ex) + entry.model_dump_json() + "\n")


def _entries() -> tuple[_AnyEntry, ...]:
    return tuple(_ENTRY.validate_json(line) for line in _text_of_record(current()).splitlines())


def git_said(f: git.Failed) -> str:
    """What git said, from both of its streams."""
    return " ".join(s for s in (f.stderr.strip(), f.stdout.strip()) if s) or f"git exited with {f.code}"


# ---- the life of a run ---------------------------------------------------------------------------------------------

class State(enum.Enum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RECORDED = "recorded"
    PUSHED = "pushed"
    PUSH_REFUSED = "push refused"


class _Event(enum.Enum):
    RUN_BEGINS = enum.auto()
    OPERATION_RETURNED_NOTHING = enum.auto()
    OPERATION_RETURNED_A_REASON_OR_RAISED = enum.auto()
    REMOTE_GIVEN = enum.auto()
    NO_REMOTE = enum.auto()
    PUSH_ACCEPTED = enum.auto()
    PUSH_REFUSED = enum.auto()


class Outcome(Shape):
    final_state: State
    shown_reason: str | None      # what the operation returned, or `Type: message` of what it raised; None when it succeeded
    record_path: str      # relative to the repository root


_E, _S = _Event, State
_TRANSITIONS: dict[tuple[State | None, _Event], State] = {
    (None, _E.RUN_BEGINS): _S.RUNNING,
    (_S.RUNNING, _E.OPERATION_RETURNED_NOTHING): _S.SUCCEEDED,
    (_S.RUNNING, _E.OPERATION_RETURNED_A_REASON_OR_RAISED): _S.FAILED,
    (_S.SUCCEEDED, _E.REMOTE_GIVEN): _S.RECORDED,
    (_S.FAILED, _E.REMOTE_GIVEN): _S.RECORDED,
    (_S.SUCCEEDED, _E.NO_REMOTE): _S.SUCCEEDED,      # stays: the run is over
    (_S.FAILED, _E.NO_REMOTE): _S.FAILED,
    (_S.RECORDED, _E.PUSH_ACCEPTED): _S.PUSHED,
    (_S.RECORDED, _E.PUSH_REFUSED): _S.PUSH_REFUSED,
}


def _after(state: State | None, event: _Event) -> State:
    """The state a run moves to, or an error: a pair that is not in the table does not happen."""
    if (state, event) not in _TRANSITIONS:
        raise LookupError(f"a run that is {state.name if state else 'not begun'} has no move for the event {event.name}")
    return _TRANSITIONS[(state, event)]


def _write_started(ex: Execution, written: str) -> None:
    _append(_StartedEntry(name=ex.name, request=ex.request))


def _write_failed(ex: Execution, written: str) -> None:
    _append(_FailedEntry(reason=written))


def _commit_record(ex: Execution, written: str) -> None:
    """Commit the record folder as one commit of its own: nothing is written to the record after it, because a committed record may not change (the pre-push hook refuses it).
    A commit that cannot be made is noted in the record, which is then not committed and may still be written."""
    root = Path(ex.root)
    committed = any(isinstance(e, CommittedEntry) for e in _entries())      # also true of an old `published` entry
    try:
        message = commit.render(commit.Commit(type="chore", scope=ex.name, subject=_SUBJECT_COMMITTED if committed else _SUBJECT_NOTHING))
    except ValueError as e:
        return _append(_FailedEntry(reason=f"the record's commit message cannot be made: {e}"))
    for step, result in (("add", lambda: git.add(root, (ex.folder,))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return _append(_FailedEntry(reason=f"git {step} of the record failed: {git_said(done)}"))      # not committed: the record may still be written


# What happens on entering a state. A state not listed has nothing to do.
_ON_ENTERING: dict[State, Callable[[Execution, str], None]] = {
    State.RUNNING: _write_started,
    State.FAILED: _write_failed,
    State.RECORDED: _commit_record,
}


def _push(ex: Execution, remote: str) -> _Event:
    """Push HEAD to the remote, which carries every commit of the run. A push the remote refuses is rebased once and tried again. Nothing is written: the record is committed."""
    root = Path(ex.root)
    first = git.push(root, remote, "HEAD")
    if isinstance(first, git.Done):
        return _E.PUSH_ACCEPTED
    if isinstance(git.pull_rebase(root, remote), git.Failed):
        return _E.PUSH_REFUSED
    return _E.PUSH_ACCEPTED if isinstance(git.push(root, remote, "HEAD"), git.Done) else _E.PUSH_REFUSED


def _enter(state: State, ex: Execution, written: str = "") -> None:
    _state.set(state)
    if state in _ON_ENTERING:
        _ON_ENTERING[state](ex, written)


def _start(name: str, env: Environment) -> Execution:
    """Begin a run: its id is the time in New York and six random hex characters, so two runs in one second never share a folder."""
    stamp = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M%S")
    id = f"{stamp}-{secrets.token_hex(3)}"
    ex = Execution(id=id, name=name, root=env.root, folder=f"{env.operations}/{name}/runs/{id}", request=env.request)
    _current.set(ex)
    _enter(_after(None, _E.RUN_BEGINS), ex)
    return ex


def run(operation: Callable[[Execution], str | None], *, name: str, env: Environment) -> Outcome:
    """Take a run through its life: the operation, then its record, then the push when a remote is given. `operation` returns None or the reason it stopped."""
    ex = _start(name, env)
    try:
        shown = written = operation(ex)
    except Exception as e:
        shown, written = f"{type(e).__name__}: {e}", traceback.format_exc()      # the record keeps the traceback, once
    state = _after(State.RUNNING, _E.OPERATION_RETURNED_NOTHING if shown is None else _E.OPERATION_RETURNED_A_REASON_OR_RAISED)
    _enter(state, ex, written or "")
    if env.remote is None:
        state = _after(state, _E.NO_REMOTE)      # stays: the run is over
    else:
        state = _after(state, _E.REMOTE_GIVEN)
        _enter(state, ex)
        state = _after(state, _push(ex, env.remote))
        _enter(state, ex)
    return Outcome(final_state=state, shown_reason=shown, record_path=f"{ex.folder}/{RECORD}")
