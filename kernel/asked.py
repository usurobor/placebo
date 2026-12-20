"""Pure: which operations a request asks for, and the words around that. Nothing here reads the environment or git."""
import re


def requested(paths: tuple[str, ...], package: str) -> tuple[str, ...]:
    """The operations whose request file is among `paths`, in the order met, each once. Any other path asks for nothing."""
    found = (m.group(1) for p in paths if (m := re.fullmatch(rf"{re.escape(package)}/([^/]+)/REQUEST\.md", p)))
    return tuple(dict.fromkeys(found))


def named(op: str) -> tuple[str, ...]:
    """The operations a person named by hand: the words of the input, none when it is empty."""
    return tuple(op.split())


def without_operation(asked: tuple[str, ...], known: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(n for n in asked if n not in known)


def complaint(missing: tuple[str, ...], package: str) -> str:
    return "; ".join(f"no operation {package}/{n}" for n in missing)


def last_line(text: str) -> str:
    """The text of a request: the last line of its file, as `tail -n 1` gives it."""
    lines = text.splitlines()
    return lines[-1] if lines else ""
