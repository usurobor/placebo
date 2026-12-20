"""Effects: what every kernel shares: load the operation, make the one call into core, and say what came of it."""
from core import start
from core.shape import Shape
from kernel import load



class Launched(Shape):
    line: str      # what to print
    succeeded: bool
    on_stderr: bool      # the line is the kernel's own complaint (no such operation, or core itself failed), not the account of a run


def launch(name: str, env: start.Environment) -> Launched:
    """Run the named operation of `env.operations` in `env` and say how it went. Nothing here orders the run: `start.run` does."""
    try:
        operation = load.load(name, env.operations)
    except LookupError as e:
        return Launched(line=f"kernel: {e}", succeeded=False, on_stderr=True)
    try:
        outcome = start.run(operation, name=name, env=env)
    except Exception as e:      # only what escaped core itself: the operation's own errors are caught inside the run
        return Launched(line=f"{name}: core failed: {type(e).__name__}: {e}", succeeded=False, on_stderr=True)
    return _account(name, outcome)


def _account(name: str, outcome: start.Outcome) -> Launched:
    shown = outcome.shown_reason
    return Launched(line=f"{name}: {'succeeded' if shown is None else f'stopped: {shown}'}; record: {outcome.record_path}", succeeded=shown is None, on_stderr=False)
