"""Effects: what every kernel shares: wake the machine with the operations it can load, and say what came of each request."""
import sys

from core import start
from core.shape import Shape
from kernel import load


class Line(Shape):
    text: str      # what to print
    succeeded: bool
    on_stderr: bool      # the line is the kernel's own complaint (core itself failed), or a waking that stopped, not the account of a request answered


def wake(env: start.Environment) -> tuple[Line, ...]:
    """Wake the machine and let it run until idle: one line for each request it answered, or one saying nothing was pending. Nothing here orders the work: `start.run_until_idle` does."""
    try:
        outcomes = start.run_until_idle(env, lambda name: load.find(name, env.operations))
    except Exception as e:      # only what escaped core itself: the operations' own errors are caught inside the run
        return (Line(text=f"core failed: {type(e).__name__}: {e}", succeeded=False, on_stderr=True),)
    return tuple(_account(o) for o in outcomes) or (Line(text="No request is pending; nothing to run.", succeeded=True, on_stderr=False),)


def say(lines: tuple[Line, ...], summary: str | None = None) -> int:
    """Print each line, and append it to the file `summary` when there is one. The exit code: 0 when every line succeeded, 1 otherwise."""
    for line in lines:
        print(line.text, file=sys.stderr if line.on_stderr else sys.stdout)
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(line.text + "\n")
    return 0 if all(line.succeeded for line in lines) else 1


def _account(outcome: start.Outcome) -> Line:
    shown = outcome.shown_reason
    if not outcome.name:      # the waking stopped before it took a request
        return Line(text=f"stopped: {shown}", succeeded=False, on_stderr=True)
    record = f"; record: {outcome.record_path}" if outcome.record_path else ""
    done = "succeeded" if outcome.attempts == 1 else f"succeeded after {outcome.attempts} attempts"
    return Line(text=f"{outcome.name}: {done if shown is None else f'stopped: {shown}'}{record}", succeeded=shown is None, on_stderr=False)
