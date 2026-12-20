"""Effects: files on disk."""
import os
import pathlib
import tempfile

from pydantic import BaseModel, ConfigDict


class Missing(BaseModel):
    model_config = ConfigDict(frozen=True)


def read(path: pathlib.Path) -> str | Missing:
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return Missing()


def write(path: pathlib.Path, text: str) -> None:
    """Write whole or not at all: to a temporary file in the same folder, then a rename."""
    data = text.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        pathlib.Path(tmp).unlink(missing_ok=True)
        raise


def remove(path: pathlib.Path) -> None:
    path.unlink(missing_ok=True)


def exists(path: pathlib.Path) -> bool:
    return path.exists()
