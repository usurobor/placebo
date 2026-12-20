"""Effects: the life of a run as a state machine, and the facts of the current run with its record, one JSON line per entry, written whole to disk after each."""
import contextvars
import enum
import secrets
import traceback
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType
from typing import Annotated, Literal, NamedTuple, assert_never
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, AwareDatetime, Field, TypeAdapter

from core import _commit as commit, _repo as repo
from core._shape import Shape
from infra import claude, fs, git



def _read_only(files: Mapping[str, str]) -> Mapping[str, str]:
    """A private copy that cannot be written to: a path to the text of that file."""
    return MappingProxyType(dict(files))


_Files = Annotated[Mapping[str, str], AfterValidator(_read_only)]


class Environment(Shape):
    """What a kernel establishes before a run, and all it knows of it. `operations` is the folder under `root` that holds the operations: core derives where a run's record goes from it and the operation's name."""
    root: str      # the repository folder
    remote: str | None      # where the run pushes; None: nothing is pushed
    request: str      # the text that asked for the run
    operations: str = "ops"


class Execution(Shape):
    """What an operation is given: the files of the repository and the commit they are at, read once when the run began, when the run began, and the request."""
    id: str
    name: str      # a label from the caller, the operation's name; this module attaches no meaning to it
    root: str      # the repository folder
    folder: str      # relative to root: where this run's record goes
    files: _Files      # the files git tracks at the start of the run: path to text
    head: str      # the short hash of the commit those files are at
    started: AwareDatetime      # when the run began, in New York
    request: str = ""


class Change(Shape):
    """What an operation returns when it has a result: the files to write (a file of empty text is removed) and the commit message that says what it found, as a value. The run writes the files and commits them with the record of the run, in one commit."""
    files: _Files      # path to the new text of that file; a file of empty text is removed
    message: commit.Commit      # the typed message: this module renders and checks it when it commits, and a message that breaks the schema fails the run like a refused commit


class Failed(Shape):
    """What an operation returns when it could not do its work: the reason, which the record keeps and the run prints."""
    reason: str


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


class ChangedEntry(_Entry):
    kind: Literal["changed"] = "changed"
    paths: tuple[str, ...]      # the files the operation asked to write; written just before the commit that holds the record


class _CommittedEntry(_Entry):
    """What an operation's own commit left in a record until 20 December 2026: records already stored carry it, so it is still read. Nothing writes it."""
    kind: Literal["committed"] = "committed"
    paths: tuple[str, ...]


class _PublishedEntry(_CommittedEntry):
    """The kind that entry had before it was renamed. Nothing writes it."""
    kind: Literal["published"] = "published"      # type: ignore[assignment]


class _FailedEntry(_Entry):
    kind: Literal["failed"] = "failed"
    reason: str


_AnyEntry = _StartedEntry | CalledEntry | RejectedEntry | AcceptedEntry | ChangedEntry | _CommittedEntry | _PublishedEntry | _FailedEntry
_ENTRY: TypeAdapter[_AnyEntry] = TypeAdapter(Annotated[_AnyEntry, Field(discriminator="kind")])
RECORD = "record.jsonl"
_SUBJECT_RECORD_ONLY = "a run that committed nothing, record only"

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


# ---- the life of a run ---------------------------------------------------------------------------------------------

class State(enum.Enum):
    RUNNING = "running"
    COMMITTING = "committing"      # the operation's change is being committed together with the record
    COMMITTED = "committed"      # one commit holds the change and the record
    FAILED = "failed"      # the failure is in the record, which is not yet committed
    RECORDED = "recorded"      # one commit holds the record alone, with the failure in it
    PUSHED = "pushed"
    PUSH_REFUSED = "push refused"


class _Event(enum.Enum):
    RUN_BEGINS = enum.auto()
    OPERATION_RETURNED_A_CHANGE = enum.auto()
    OPERATION_FAILED = enum.auto()      # it returned a Failed, or raised
    COMMIT_MADE = enum.auto()
    COMMIT_REFUSED = enum.auto()
    RECORD_COMMITTED = enum.auto()
    RECORD_NOT_COMMITTED = enum.auto()
    PUSH_ACCEPTED = enum.auto()
    PUSH_REFUSED = enum.auto()


class Outcome(Shape):
    final_state: State
    shown_reason: str | None      # what the operation returned, or `Type: message` of what it raised, or why a commit was refused; None when the run went through
    record_path: str      # relative to the repository root


class _Said(Shape):
    """What the effects of a run are told besides the run itself, and what they hand on."""
    change: Change | None = None      # what the operation asked for, when it asked
    written: str = ""      # for the record when the run fails: the reason, or the traceback of a raise
    shown: str | None = None      # for the person: the reason, or `Type: message`
    remote: str | None = None      # where to push; None: nothing is pushed


class _Next(NamedTuple):
    """What an effect found out: the event that follows, and what is now said."""
    event: _Event
    said: _Said


_Effect = Callable[[Execution, _Said], _Next | None]      # None: nothing follows, and the run stays in the state it is in


class _Row(NamedTuple):
    to: State
    effect: _Effect


def _write_started(ex: Execution, said: _Said) -> None:
    _append(_StartedEntry(name=ex.name, request=ex.request))


def _commit_change(ex: Execution, said: _Said) -> _Next:
    """Render the message, complete the record, write the files, and make ONE commit of the files and the record folder."""
    assert said.change is not None
    change, root = said.change, Path(ex.root)
    try:
        message = commit.to_text(change.message)
    except ValueError as e:
        why = f"the commit message was refused: {e}"
        return _Next(_Event.COMMIT_REFUSED, said.model_copy(update={"written": why, "shown": why}))
    paths = tuple(change.files)
    _append(ChangedEntry(paths=paths))
    repo.write(root, change.files)
    for step, result in (("add", lambda: git.add(root, (*paths, ex.folder))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            why = f"git {step} of the change was refused: {git.said(done)}"
            return _Next(_Event.COMMIT_REFUSED, said.model_copy(update={"written": why, "shown": why}))
    return _Next(_Event.COMMIT_MADE, said)


def _undo_the_change(ex: Execution, said: _Said) -> _Next | None:
    """The commit was refused: nothing of it stays staged or written, then the run fails like any other."""
    assert said.change is not None
    root, paths = Path(ex.root), tuple(said.change.files)
    unstaged = git.unstage(root, (*paths, ex.folder))
    left = [git.said(unstaged)] if isinstance(unstaged, git.Failed) else []
    if (problem := repo.put_back(root, paths)) is not None:
        left.append(problem)
    why = said.written + (f" (and it could not all be undone: {'; '.join(left)})" if left else "")
    return _write_failed(ex, said.model_copy(update={"written": why, "shown": why}))


def _write_failed(ex: Execution, said: _Said) -> _Next:
    """Write the failure, then commit the record alone: nothing is written to the record after its commit, because a committed record may not change (the pre-push hook refuses it).
    A record that cannot be committed (git refuses, or the name cannot be a commit scope) stays on disk uncommitted, with that noted in it."""
    _append(_FailedEntry(reason=said.written))
    root = Path(ex.root)
    try:
        message = commit.to_text(commit.Commit(type="chore", scope=ex.name, subject=_SUBJECT_RECORD_ONLY))
    except ValueError as e:
        return _record_refused(said, f"the record's commit message cannot be made: {e}")
    for step, result in (("add", lambda: git.add(root, (ex.folder,))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return _record_refused(said, f"git {step} of the record failed: {git.said(done)}")
    return _Next(_Event.RECORD_COMMITTED, said)


def _record_refused(said: _Said, why: str) -> _Next:
    return _Next(_Event.RECORD_NOT_COMMITTED, said.model_copy(update={"written": why, "shown": f"{said.shown}; {why}"}))


def _note_the_record_is_uncommitted(ex: Execution, said: _Said) -> None:
    _append(_FailedEntry(reason=said.written))      # the record is not committed: it may still be written


def _push(ex: Execution, said: _Said) -> _Next | None:
    """Push HEAD to the remote, which carries the run's commit. A push the remote refuses is rebased once and tried again. Nothing is written: the record is committed.
    With no remote nothing is pushed and the run ends here: one run on a local repository is one tick of its state."""
    if said.remote is None:
        return None
    root = Path(ex.root)
    if isinstance(git.push(root, said.remote, "HEAD"), git.Done):
        return _Next(_Event.PUSH_ACCEPTED, said)
    if isinstance(git.pull_rebase(root, said.remote), git.Failed):
        return _Next(_Event.PUSH_REFUSED, said)
    return _Next(_Event.PUSH_ACCEPTED if isinstance(git.push(root, said.remote, "HEAD"), git.Done) else _Event.PUSH_REFUSED, said)


_E, _S = _Event, State
_NOTHING: _Effect = lambda ex, said: None
# The life of a run: one table. A row says where a run goes on an event, and the effect that happens on that row. An effect that finds out something (a commit, a push) returns the event that follows.
_TRANSITIONS: dict[tuple[State | None, _Event], _Row] = {
    (None, _E.RUN_BEGINS): _Row(_S.RUNNING, lambda ex, said: _write_started(ex, said)),
    (_S.RUNNING, _E.OPERATION_RETURNED_A_CHANGE): _Row(_S.COMMITTING, _commit_change),
    (_S.RUNNING, _E.OPERATION_FAILED): _Row(_S.FAILED, _write_failed),
    (_S.COMMITTING, _E.COMMIT_MADE): _Row(_S.COMMITTED, _push),
    (_S.COMMITTING, _E.COMMIT_REFUSED): _Row(_S.FAILED, _undo_the_change),
    (_S.FAILED, _E.RECORD_COMMITTED): _Row(_S.RECORDED, _push),
    (_S.FAILED, _E.RECORD_NOT_COMMITTED): _Row(_S.FAILED, lambda ex, said: _note_the_record_is_uncommitted(ex, said)),
    (_S.COMMITTED, _E.PUSH_ACCEPTED): _Row(_S.PUSHED, _NOTHING),
    (_S.COMMITTED, _E.PUSH_REFUSED): _Row(_S.PUSH_REFUSED, _NOTHING),
    (_S.RECORDED, _E.PUSH_ACCEPTED): _Row(_S.PUSHED, _NOTHING),
    (_S.RECORDED, _E.PUSH_REFUSED): _Row(_S.PUSH_REFUSED, _NOTHING),
}


def _after(state: State | None, event: _Event) -> _Row:
    """The row a run follows, or an error: a pair that is not in the table does not happen."""
    if (state, event) not in _TRANSITIONS:
        raise LookupError(f"a run that is {state.name if state else 'not begun'} has no move for the event {event.name}")
    return _TRANSITIONS[(state, event)]


def _live(state: State | None, event: _Event, ex: Execution, said: _Said) -> tuple[State, _Said]:
    """Follow the table from a state and an event until an effect has nothing more to say."""
    while True:
        row = _after(state, event)
        state = row.to
        _state.set(state)
        found = row.effect(ex, said)
        if found is None:
            return state, said
        event, said = found


def _start(name: str, env: Environment) -> Execution:
    """Begin a run: its id is the time in New York and six random hex characters, so two runs in one second never share a folder. The files and the commit the operation is given are read here, once."""
    started = datetime.now(ZoneInfo("America/New_York"))
    id = f"{started.strftime('%Y-%m-%d-%H%M%S')}-{secrets.token_hex(3)}"
    root = Path(env.root)
    ex = Execution(id=id, name=name, root=env.root, folder=f"{env.operations}/{name}/runs/{id}", files=repo.read(root), head=repo.head(root), started=started, request=env.request)
    _current.set(ex)
    _live(None, _E.RUN_BEGINS, ex, _Said())
    return ex


def _what_the_operation_said(operation: Callable[[Execution], Change | Failed], ex: Execution, remote: str | None) -> tuple[_Event, _Said]:
    try:
        result = operation(ex)
        match result:
            case Change():
                return _E.OPERATION_RETURNED_A_CHANGE, _Said(change=result, remote=remote)
            case Failed(reason=reason):
                return _E.OPERATION_FAILED, _Said(written=reason, shown=reason, remote=remote)
            case _ as never:      # the type checker proves this unreachable; a value of another type raises here and is recorded as a raise
                assert_never(never)
    except Exception as e:
        return _E.OPERATION_FAILED, _Said(written=traceback.format_exc(), shown=f"{type(e).__name__}: {e}", remote=remote)      # the record keeps the traceback, once


def run(operation: Callable[[Execution], Change | Failed], *, name: str, env: Environment) -> Outcome:
    """Take a run through its life: the operation, then one commit, then the push when a remote is given. `operation` returns the change it wants or a failure."""
    ex = _start(name, env)
    event, said = _what_the_operation_said(operation, ex, env.remote)
    state, said = _live(State.RUNNING, event, ex, said)
    return Outcome(final_state=state, shown_reason=said.shown, record_path=f"{ex.folder}/{RECORD}")
