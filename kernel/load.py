"""Effects: find the operations in `ops/` and import one. The contract of an operation is `run(execution) -> Succeeded | Failed`; nothing else of it is known here."""
import importlib
import re
from pathlib import Path
from typing import Callable

from core.execution import Execution, Failed, Succeeded

Operation = Callable[[Execution], Succeeded | Failed]
NAME = re.compile(r"[a-z][a-z0-9_]*")


def names(root: Path, package: str = "ops") -> tuple[str, ...]:
    """The folders under `<root>/<package>/` that hold a `run.py`, sorted."""
    folder = root / package
    return tuple(sorted(p.name for p in folder.iterdir() if p.is_dir() and NAME.fullmatch(p.name) and (p / "run.py").is_file())) if folder.is_dir() else ()


def load(name: str, package: str = "ops") -> Operation:
    """The `run` of `<package>.<name>.run`. An unknown name, or a module without `run`, raises LookupError naming the operation."""
    module_name = f"{package}.{name}.run"
    if not NAME.fullmatch(name):
        raise LookupError(f"no operation named {name!r}: a name is lower-case letters, digits and underscores")
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as e:
        if e.name is not None and module_name.startswith(e.name):      # the operation itself is missing; a module it imports that is missing is a broken operation
            raise LookupError(f"no operation named {name!r}: there is no {module_name.replace('.', '/')}.py") from e
        raise
    run = getattr(module, "run", None)
    if not callable(run):
        raise LookupError(f"operation {name!r} has no `run`: {module_name} must define `run(execution) -> Succeeded | Failed`")
    return run  # type: ignore[no-any-return]


def find(name: str, package: str = "ops") -> Operation | None:
    """What `load` gives, or None when there is no such operation: the function core is handed to find the operation a request names."""
    try:
        return load(name, package)
    except LookupError:
        return None
