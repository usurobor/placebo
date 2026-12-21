"""Effects: the life around runs as a state machine (waking, syncing, running, committing, pushing, and back), and the facts of the current run with its record, one JSON line per entry, written whole to disk after each."""
import contextvars
import enum
import re
import secrets
import traceback
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal, NamedTuple, assert_never
from zoneinfo import ZoneInfo

from base.shape import Aware, Field, ReadOnlyTexts, Shape, reader
from core import _commit as commit, _repo as repo
from infra import claude, fs, git



class Environment(Shape):
    """What a kernel establishes before it wakes the machine, and all it knows. `operations` is the folder under `root` that holds the operations: a request is a file `<operations>/<name>/requests/<any-name>.md`, and a run's record goes under `<operations>/<name>/runs/`."""
    root: str      # the repository folder
    remote: str | None      # where the machine pulls from and pushes to; None: it does neither
    operations: str = "ops"


class Execution(Shape):
    """What an operation is given: the files of the repository, its own files, and the commit they are at, read once when the run began, when the run began, and the request."""
    id: str
    name: str      # a label from the caller, the operation's name; this module attaches no meaning to it
    root: str      # the repository folder
    folder: str      # relative to root: where this run's record goes
    files: ReadOnlyTexts      # the files git tracks at the start of the run: path to text
    own_files: ReadOnlyTexts      # the tracked text files of this operation's folder, except `runs/` and `requests/`: path relative to that folder to text
    head: str      # the short hash of the commit those files are at
    started: Aware      # when the run began, in New York
    request: str = ""      # the whole text of the request file this run answers


class Succeeded(Shape):
    """What an operation returns when its run went well: the commit message that says what it found, as a value. The files it changed it wrote through `write_file`; the run commits them with the record, in one commit, with this message."""
    message: commit.Commit      # the typed message: this module renders and checks it when it commits, and a message that breaks the schema fails the run like a refused commit


class Fault(Exception):
    """A fault of the outside world: the model call timed out, the process died, the model gave no usable reply. Nobody in an operation can deal with it, so a step that meets one raises `Fault(reason)` and the run stops there. The reason is what the record keeps and the run prints, with no traceback, and every file the run wrote is put back as it was. A bug is any other exception."""


def _now() -> datetime:
    return datetime.now(timezone.utc)


class _Entry(Shape):
    at: datetime = Field(default_factory=_now)


class _StartedEntry(_Entry):
    kind: Literal["started"] = "started"
    name: str
    request: str
    request_path: str = ""      # the request file this run answers; records stored before 21 December 2026 have none


class CalledEntry(_Entry):
    kind: Literal["called"] = "called"
    receipt: claude.Receipt
    attempt: int


class RejectedEntry(_Entry):
    kind: Literal["rejected"] = "rejected"
    reason: str


class AcceptedEntry(_Entry):
    kind: Literal["accepted"] = "accepted"


class WroteEntry(_Entry):
    kind: Literal["wrote"] = "wrote"
    path: str      # a file of the repository, from its root, that the operation wrote
    characters: int


class ChangedEntry(_Entry):
    kind: Literal["changed"] = "changed"
    paths: tuple[str, ...]      # the files the operation wrote, in the order it first wrote them; written just before the commit that holds the record


class _CommittedEntry(_Entry):
    """What an operation's own commit left in a record until 20 December 2026: records already stored carry it, so it is still read. Nothing writes it."""
    kind: Literal["committed"] = "committed"
    paths: tuple[str, ...]


class _PublishedEntry(_CommittedEntry):
    """The kind that entry had before it was renamed. Nothing writes it."""
    kind: Literal["published"] = "published"      # type: ignore[assignment]


class _FaultedEntry(_Entry):
    kind: Literal["faulted"] = "faulted"
    reason: str      # the fault of this attempt; the run goes on with another
    attempt: int      # the number of the attempt that met it, from 1


class _FailedEntry(_Entry):
    kind: Literal["failed"] = "failed"
    reason: str


_AnyEntry = _StartedEntry | CalledEntry | RejectedEntry | AcceptedEntry | WroteEntry | ChangedEntry | _FaultedEntry | _CommittedEntry | _PublishedEntry | _FailedEntry
_ENTRY = reader(Annotated[_AnyEntry, Field(discriminator="kind")])
RECORD = "record.jsonl"
MOST_ATTEMPTS_IN_A_RUN = 3      # a fault is tried again until this many attempts have been made in all; a bug is not tried again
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


def _running(what: str) -> Execution:
    """The run, while it is RUNNING. In any other state the record is closed and a write of any kind raises."""
    ex = current()
    state = _state.get()
    if state is not State.RUNNING:
        raise RuntimeError(f"run {ex.id} cannot write to {what}: it is {state.name if state else 'not begun'}, and only a RUNNING run writes (the failed entry is written by the move into FAILED)")
    return ex


def note(entry: _AnyEntry) -> None:
    """Append one entry, while the run is RUNNING. In any other state the record is closed and this raises."""
    _running("its record")
    _append(entry)


def _inside(root: Path, path: str) -> str:
    """The path as written from the root of the repository, or an error: the path must stay inside the repository (a link out of it counts as outside), and none of it may be `.git`, or a folder `runs/` or `requests/`, which are core's own."""
    try:
        rel = (root / path).resolve().relative_to(root.resolve())
    except ValueError:
        raise ValueError(f"{path!r} is outside the repository: a run writes only files of the repository, by a path from its root") from None
    if not rel.parts:
        raise ValueError(f"{path!r} is the repository itself, not a file of it")
    if ".git" in rel.parts or {"runs", "requests"} & set(rel.parts[:-1]):
        raise ValueError(f"{path!r} is under .git, runs/ or requests/: git, the records and the requests are core's own")
    return rel.as_posix()


def write_file(path: str, text: str) -> None:
    """Put the text into the file at `path`, written from the repository's root, while the run is RUNNING; the record notes it. The file is committed with the run when it succeeds, and put back as it was when it does not."""
    ex = _running("a file")
    rel = _inside(Path(ex.root), path)
    fs.write(Path(ex.root) / rel, text)
    _append(WroteEntry(path=rel, characters=len(text)))


def _written() -> tuple[str, ...]:
    """The files the attempt wrote so far, each once, in the order first written: core remembers them in the record. What an earlier attempt wrote was put back when it faulted, so only what follows the last fault counts."""
    this_attempt: list[WroteEntry] = []
    for e in _entries():
        if isinstance(e, _FaultedEntry):
            this_attempt.clear()
        elif isinstance(e, WroteEntry):
            this_attempt.append(e)
    return tuple(dict.fromkeys(e.path for e in this_attempt))


def _append(entry: _AnyEntry) -> None:
    """The file is rewritten whole (a temporary file, then a rename), so it is complete on disk after every entry."""
    ex = current()
    fs.write(_record_path(ex), _text_of_record(ex) + entry.model_dump_json() + "\n")


def _entries() -> tuple[_AnyEntry, ...]:
    return tuple(_ENTRY.validate_json(line) for line in _text_of_record(current()).splitlines())


# ---- the life of the machine ----------------------------------------------------------------------------------------

class State(enum.Enum):
    IDLE = "idle"      # no request is pending, or the waking has ended
    SYNCING = "syncing"      # the repository is brought up to date, and the next request is looked for
    RUNNING = "running"
    COMMITTING = "committing"      # the files the run wrote are being committed together with the record
    COMMITTED = "committed"      # one commit holds the files the run wrote, the record and the removal of the request
    FAILED = "failed"      # the failure is in the record, which is not yet committed
    RECORDED = "recorded"      # one commit holds the record alone, with the failure in it, and the removal of the request
    DECLINING = "declining"      # the request names no operation, and its removal is being committed
    DECLINED = "declined"      # one commit holds the removal of that request
    PUSHED = "pushed"
    PUSH_REFUSED = "push refused"


class _Event(enum.Enum):
    WOKEN = enum.auto()
    REQUEST_PENDING = enum.auto()
    NOTHING_PENDING = enum.auto()
    SYNC_FAILED = enum.auto()
    REQUEST_NAMES_NO_OPERATION = enum.auto()
    DECLINE_COMMITTED = enum.auto()
    DECLINE_NOT_COMMITTED = enum.auto()
    OPERATION_SUCCEEDED = enum.auto()
    OPERATION_FAULTED = enum.auto()      # it raised Fault, and attempts are left
    OPERATION_FAULTED_LAST_TIME = enum.auto()      # it raised Fault, and this was the last attempt
    OPERATION_FAILED = enum.auto()      # it raised any other exception: a bug
    COMMIT_MADE = enum.auto()
    COMMIT_REFUSED = enum.auto()
    RECORD_COMMITTED = enum.auto()
    RECORD_NOT_COMMITTED = enum.auto()
    PUSH_NOT_NEEDED = enum.auto()
    PUSH_ACCEPTED = enum.auto()
    PUSH_REFUSED = enum.auto()
    RUN_OVER = enum.auto()
    WAKING_ENDS = enum.auto()


class Outcome(Shape):
    """What one request came to, for the kernel to print: one per request the machine took, in order. A waking that stopped before it could take a request says so in one outcome with no name."""
    name: str      # the operation the request names; "" when the waking stopped before a request was taken
    request_path: str      # the request file; "" as above
    final_state: State      # where the request's part of the waking ended
    shown_reason: str | None      # what the operation returned, or `Type: message` of what it raised, or why a commit, a push or a pull failed; None when the request was answered and pushed
    record_path: str      # relative to the repository root; "" when the request made no run (it named no operation, or the waking stopped)
    attempts: int = 1      # how many times the operation was called for this request: more than 1 means it faulted and was tried again


class _Request(Shape):
    path: str
    operation: str
    text: str


class _Said(Shape):
    """What the effects of the machine are told besides the run itself, and what they hand on."""
    request: _Request | None = None      # the request being answered
    ex: Execution | None = None      # its run, once begun
    succeeded: Succeeded | None = None      # what the operation returned, when it succeeded
    written: str = ""      # for the record when the run fails: the reason, or the traceback of a raise
    shown: str | None = None      # for the person: the reason, or `Type: message`
    attempt: int = 1      # the number of the attempt being made, or the last one made
    outcomes: tuple[Outcome, ...] = ()      # one for each request answered so far in this waking


Operation = Callable[[Execution], Succeeded]
Loader = Callable[[str], Operation | None]      # an operation's name to the operation; None: there is no such operation


class _Life(NamedTuple):
    """What stays the same through a waking: the environment, and how to find an operation."""
    env: Environment
    load: Loader


class _Next(NamedTuple):
    """What an effect found out: the event that follows, and what is now said."""
    event: _Event
    said: _Said


_Effect = Callable[[_Life, _Said], _Next | None]      # None: nothing follows, and the machine stays in the state it is in


class _Row(NamedTuple):
    to: State
    effect: _Effect
    ends: bool = False      # the move closes the part of the waking that answered one request: an outcome is kept for it, with the state it leaves


def _the(said: _Said) -> tuple[Execution, _Request]:
    """The run and the request in the middle of a run: the table does not reach a run's rows without them."""
    assert said.ex is not None and said.request is not None
    return said.ex, said.request


def _requests(files: Mapping[str, str], operations: str) -> tuple[_Request, ...]:
    """The requests among the files of the repository, in sorted path order: `<operations>/<name>/requests/<any-name>.md`."""
    pattern = re.compile(rf"{re.escape(operations)}/([^/]+)/requests/[^/]+\.md")
    return tuple(_Request(path=p, operation=m.group(1), text=files[p]) for p in sorted(files) if (m := pattern.fullmatch(p)))


def _sync(life: _Life, said: _Said) -> _Next:
    """Bring the repository up to date (`git pull --rebase` when there is a remote; nothing without one), then look for the first pending request."""
    root, fresh = Path(life.env.root), _Said(outcomes=said.outcomes)
    if life.env.remote is not None and isinstance(pulled := git.pull_rebase(root, life.env.remote), git.Failed):
        why = f"git pull --rebase from {life.env.remote} failed: {git.said(pulled)}"
        return _Next(_E.SYNC_FAILED, fresh.model_copy(update={"written": why, "shown": why}))
    if not (asked := _requests(repo.read(root), life.env.operations)):
        return _Next(_E.NOTHING_PENDING, fresh)
    event = _E.REQUEST_PENDING if life.load(asked[0].operation) is not None else _E.REQUEST_NAMES_NO_OPERATION
    return _Next(event, fresh.model_copy(update={"request": asked[0]}))


def _what_the_operation_said(operation: Operation, ex: Execution, attempt: int) -> tuple[_Event, _Said]:
    try:
        result = operation(ex)
        match result:
            case Succeeded():
                return _E.OPERATION_SUCCEEDED, _Said(succeeded=result, attempt=attempt)
            case _ as never:      # the type checker proves this unreachable; a value of another type raises here and is recorded as a raise
                assert_never(never)
    except Fault as e:      # a fault of the outside world: the reason is the record and what is shown, with no traceback
        if attempt < MOST_ATTEMPTS_IN_A_RUN:
            return _E.OPERATION_FAULTED, _Said(written=str(e), shown=str(e), attempt=attempt)
        gave_up = f"{attempt} attempts were made, and the last one met this fault: {e}"
        return _E.OPERATION_FAULTED_LAST_TIME, _Said(written=gave_up, shown=gave_up, attempt=attempt)
    except Exception as e:
        return _E.OPERATION_FAILED, _Said(written=traceback.format_exc(), shown=f"{type(e).__name__}: {e}", attempt=attempt)      # the record keeps the traceback, once


def _own_files(files: Mapping[str, str], operation_folder: str) -> dict[str, str]:
    """The files of an operation's folder that ship with it, by path relative to the folder; its records and requests are not its own."""
    return {p.removeprefix(operation_folder + "/"): t for p, t in files.items()
            if p.startswith(operation_folder + "/") and not p.removeprefix(operation_folder + "/").startswith(("runs/", "requests/"))}


def _begin_the_run(life: _Life, said: _Said) -> _Next:
    """Read the files and the head, make the run folder, write the started entry, then call the operation. The run's id is the time in New York and six random hex characters, so two runs in one second never share a folder."""
    assert said.request is not None
    request, started = said.request, datetime.now(ZoneInfo("America/New_York"))
    run_id = f"{started.strftime('%Y-%m-%d-%H%M%S')}-{secrets.token_hex(3)}"
    root = Path(life.env.root)
    files = repo.read(root)
    ex = Execution(id=run_id, name=request.operation, root=life.env.root, folder=f"{life.env.operations}/{request.operation}/runs/{run_id}", files=files,
                   own_files=_own_files(files, f"{life.env.operations}/{request.operation}"), head=repo.head(root), started=started, request=request.text)
    _current.set(ex)
    _append(_StartedEntry(name=ex.name, request=ex.request, request_path=request.path))
    return _call_the_operation(life, said.model_copy(update={"ex": ex, "attempt": 1}))


def _call_the_operation(life: _Life, said: _Said) -> _Next:
    """Call the operation with the run's one `Execution`, the same on every attempt: the operation is not told which attempt it is. What it said is the event that follows."""
    ex, request = _the(said)
    operation = life.load(request.operation)
    assert operation is not None      # the move into RUNNING was made because the sync found it
    event, found = _what_the_operation_said(operation, ex, said.attempt)
    return _Next(event, found.model_copy(update={"request": request, "ex": ex, "outcomes": said.outcomes}))


def _try_again(life: _Life, said: _Said) -> _Next:
    """The operation faulted and attempts are left: put back every file this attempt wrote, note the fault with the number of the attempt, and call the operation again. If the files cannot be put back the run fails, and that move says why."""
    ex, _ = _the(said)
    if repo.put_back(Path(ex.root), _written()) is not None:
        return _Next(_E.OPERATION_FAILED, said)
    note(_FaultedEntry(reason=said.written, attempt=said.attempt))
    return _call_the_operation(life, said.model_copy(update={"attempt": said.attempt + 1}))


def _commit_succeeded(life: _Life, said: _Said) -> _Next:
    """Render the message, complete the record, remove the request file, and make ONE commit of the files the run wrote, the removal and the record folder. The files are on disk already: the operation wrote them."""
    assert said.succeeded is not None
    ex, request = _the(said)
    root = Path(ex.root)
    try:
        message = commit.to_text(said.succeeded.message)
    except ValueError as e:
        why = f"the commit message was refused: {e}"
        return _Next(_E.COMMIT_REFUSED, said.model_copy(update={"written": why, "shown": why}))
    paths = _written()
    _append(ChangedEntry(paths=paths))
    repo.write(root, {request.path: ""})
    for step, result in (("add", lambda: git.add(root, (*paths, request.path, ex.folder))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            why = f"git {step} of the change was refused: {git.said(done)}"
            return _Next(_E.COMMIT_REFUSED, said.model_copy(update={"written": why, "shown": why}))
    return _Next(_E.COMMIT_MADE, said)


def _undo(root: Path, paths: tuple[str, ...], also_unstaged: tuple[str, ...] = ()) -> list[str]:
    """Unstage the paths (and `also_unstaged`, which stay on disk) and put the paths back as the current commit has them (a file the change made is removed): what could not be done, one text each."""
    unstaged = git.unstage(root, (*paths, *also_unstaged))
    left = [git.said(unstaged)] if isinstance(unstaged, git.Failed) else []
    if (problem := repo.put_back(root, paths)) is not None:
        left.append(problem)
    return left


def _undo_the_change(life: _Life, said: _Said) -> _Next | None:
    """The commit was refused: nothing of it stays staged or written, and the request file is back, then the run fails like any other."""
    ex, request = _the(said)
    left = _undo(Path(ex.root), (*_written(), request.path), (ex.folder,))
    why = said.written + (f" (and it could not all be undone: {'; '.join(left)})" if left else "")
    return _write_failed(life, said.model_copy(update={"written": why, "shown": why}))


def _put_back_what_the_run_wrote(life: _Life, said: _Said) -> _Next:
    """The operation failed or raised: every file it wrote is put back as it was (a tracked file restored, a new file removed), then the failure is written."""
    ex, _ = _the(said)
    if (problem := repo.put_back(Path(ex.root), _written())) is not None:
        why = said.written + f" (and the files it wrote could not all be put back: {problem})"
        said = said.model_copy(update={"written": why, "shown": f"{said.shown}; {problem}"})
    return _write_failed(life, said)


def _write_failed(life: _Life, said: _Said) -> _Next:
    """Write the failure, then commit the record alone with the removal of the request: nothing is written to the record after its commit, because a committed record may not change (the pre-push hook refuses it).
    A record that cannot be committed (git refuses, or the name cannot be a commit scope) stays on disk uncommitted, with that noted in it."""
    ex, request = _the(said)
    _append(_FailedEntry(reason=said.written))
    root = Path(ex.root)
    try:
        message = commit.to_text(commit.Commit(type="chore", scope=ex.name, subject=_SUBJECT_RECORD_ONLY))
    except ValueError as e:
        return _record_refused(said, f"the record's commit message cannot be made: {e}")
    repo.write(root, {request.path: ""})
    for step, result in (("add", lambda: git.add(root, (request.path, ex.folder))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return _record_refused(said, f"git {step} of the record failed: {git.said(done)}")
    return _Next(_E.RECORD_COMMITTED, said)


def _record_refused(said: _Said, why: str) -> _Next:
    return _Next(_E.RECORD_NOT_COMMITTED, said.model_copy(update={"written": why, "shown": f"{said.shown}; {why}"}))


def _note_the_record_is_uncommitted(life: _Life, said: _Said) -> _Next:
    """The record is not committed, so it may still be written. The request file is put back (nothing is lost), and the waking ends: asking again would fail the same way."""
    ex, request = _the(said)
    left = _undo(Path(ex.root), (request.path,))
    _append(_FailedEntry(reason=said.written + (f" (and the request file could not be put back: {'; '.join(left)})" if left else "")))
    return _Next(_E.WAKING_ENDS, said)


def _decline(life: _Life, said: _Said) -> _Next:
    """The request names no operation: remove its file in one commit that says why. No folder is made for an operation that does not exist."""
    assert said.request is not None
    request, root = said.request, Path(life.env.root)
    why = f"{request.path} asks for the operation {request.operation!r}, which does not exist under {life.env.operations}/"
    message = commit.to_text(commit.Commit(type="chore", scope="core", subject="remove a request that names no operation", body=why + "."))
    repo.write(root, {request.path: ""})
    for step, result in (("add", lambda: git.add(root, (request.path,))), ("commit", lambda: git.commit(root, message))):
        done = result()
        if isinstance(done, git.Failed):
            return _Next(_E.DECLINE_NOT_COMMITTED, said.model_copy(update={"shown": f"{why}; git {step} of its removal failed: {git.said(done)}"}))
    return _Next(_E.DECLINE_COMMITTED, said.model_copy(update={"shown": why}))


def _put_the_request_back(life: _Life, said: _Said) -> None:
    """The removal was not committed: the file is as it was, and the waking ends."""
    assert said.request is not None
    _undo(Path(life.env.root), (said.request.path,))


def _push(life: _Life, said: _Said) -> _Next:
    """Push HEAD to the remote, which carries the run's commit. A push the remote refuses is rebased once and tried again. Nothing is written: the record is committed.
    With no remote there is nothing to push, and the run is over here."""
    if life.env.remote is None:
        return _Next(_E.PUSH_NOT_NEEDED, said)
    root = Path(life.env.root)
    if isinstance(git.push(root, life.env.remote, "HEAD"), git.Done):
        return _Next(_E.PUSH_ACCEPTED, said)
    if isinstance(rebased := git.pull_rebase(root, life.env.remote), git.Failed):
        return _push_refused(said, f"the push was refused and the rebase failed: {git.said(rebased)}")
    if isinstance(git.push(root, life.env.remote, "HEAD"), git.Done):
        return _Next(_E.PUSH_ACCEPTED, said)
    return _push_refused(said, "the push was refused twice")


def _push_refused(said: _Said, why: str) -> _Next:
    return _Next(_E.PUSH_REFUSED, said.model_copy(update={"shown": f"{said.shown}; {why}" if said.shown else why}))


_E, _S = _Event, State
_OVER: _Effect = lambda life, said: _Next(_E.RUN_OVER, said)
_ENDS: _Effect = lambda life, said: _Next(_E.WAKING_ENDS, said)
_NOTHING: _Effect = lambda life, said: None
# The life of the machine: one table. A row says where the machine goes on an event, and the effect that happens on that row. An effect that finds out something (a pull, a commit, a push) returns the event that follows.
# Any of COMMITTED, RECORDED and DECLINED moves on the same three events after its push, so those nine moves are written once, for the three states.
_AFTER_A_COMMIT: dict[_Event, _Row] = {
    _E.PUSH_NOT_NEEDED: _Row(_S.SYNCING, _sync, ends=True),
    _E.PUSH_ACCEPTED: _Row(_S.PUSHED, _OVER),
    _E.PUSH_REFUSED: _Row(_S.PUSH_REFUSED, _ENDS),
}
_TRANSITIONS: dict[tuple[State, _Event], _Row] = {
    (_S.IDLE, _E.WOKEN): _Row(_S.SYNCING, _sync),
    (_S.SYNCING, _E.REQUEST_PENDING): _Row(_S.RUNNING, _begin_the_run),
    (_S.SYNCING, _E.NOTHING_PENDING): _Row(_S.IDLE, _NOTHING),
    (_S.SYNCING, _E.SYNC_FAILED): _Row(_S.IDLE, _NOTHING, ends=True),
    (_S.SYNCING, _E.REQUEST_NAMES_NO_OPERATION): _Row(_S.DECLINING, _decline),
    (_S.DECLINING, _E.DECLINE_COMMITTED): _Row(_S.DECLINED, _push),
    (_S.DECLINING, _E.DECLINE_NOT_COMMITTED): _Row(_S.IDLE, _put_the_request_back, ends=True),
    (_S.RUNNING, _E.OPERATION_SUCCEEDED): _Row(_S.COMMITTING, _commit_succeeded),
    (_S.RUNNING, _E.OPERATION_FAULTED): _Row(_S.RUNNING, _try_again),
    (_S.RUNNING, _E.OPERATION_FAULTED_LAST_TIME): _Row(_S.FAILED, _put_back_what_the_run_wrote),
    (_S.RUNNING, _E.OPERATION_FAILED): _Row(_S.FAILED, _put_back_what_the_run_wrote),
    (_S.COMMITTING, _E.COMMIT_MADE): _Row(_S.COMMITTED, _push),
    (_S.COMMITTING, _E.COMMIT_REFUSED): _Row(_S.FAILED, _undo_the_change),
    (_S.FAILED, _E.RECORD_COMMITTED): _Row(_S.RECORDED, _push),
    (_S.FAILED, _E.RECORD_NOT_COMMITTED): _Row(_S.FAILED, _note_the_record_is_uncommitted),
    (_S.FAILED, _E.WAKING_ENDS): _Row(_S.IDLE, _NOTHING, ends=True),
    **{(state, event): row for state in (_S.COMMITTED, _S.RECORDED, _S.DECLINED) for event, row in _AFTER_A_COMMIT.items()},
    (_S.PUSHED, _E.RUN_OVER): _Row(_S.SYNCING, _sync, ends=True),
    (_S.PUSH_REFUSED, _E.WAKING_ENDS): _Row(_S.IDLE, _NOTHING, ends=True),
}


def _after(state: State, event: _Event) -> _Row:
    """The row the machine follows, or an error: a pair that is not in the table does not happen."""
    if (state, event) not in _TRANSITIONS:
        raise LookupError(f"a machine that is {state.name} has no move for the event {event.name}")
    return _TRANSITIONS[(state, event)]


def _outcome(state: State, said: _Said) -> Outcome:
    request, ex = said.request, said.ex
    return Outcome(name=request.operation if request else "", request_path=request.path if request else "", final_state=state, shown_reason=said.shown, record_path=f"{ex.folder}/{RECORD}" if ex else "", attempts=said.attempt)


def _live(state: State, event: _Event, life: _Life, said: _Said) -> tuple[State, _Said]:
    """Follow the table from a state and an event until an effect has nothing more to say."""
    while True:
        row = _after(state, event)
        if row.ends:
            said = said.model_copy(update={"outcomes": (*said.outcomes, _outcome(state, said))})
        state = row.to
        _state.set(state)
        found = row.effect(life, said)
        if found is None:
            return state, said
        event, said = found


def run_until_idle(env: Environment, load: Loader) -> tuple[Outcome, ...]:
    """Wake the machine and let it run until it is idle: every pending request is answered in sorted path order, each by one commit, and one outcome per request is returned in that order.
    `load` gives the operation a name stands for, or None. A failed pull, a refused push and a record that could not be committed end the waking; the last outcome says which."""
    return _live(_S.IDLE, _E.WOKEN, _Life(env, load), _Said())[1].outcomes
