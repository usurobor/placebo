"""Effects: the GitHub kernel, GitHub Actions glue around the call the command-line kernel makes. python3 -m kernel.github
It reads what GitHub gives (GITHUB_EVENT_NAME, GITHUB_SHA, GITHUB_EVENT_PATH, INPUT_OP, GITHUB_STEP_SUMMARY), finds the operations a push or a manual run asked for,
and for each makes the one call into core with the remote `origin`."""
import os
import sys
from collections.abc import Mapping
from pathlib import Path

from pydantic import BaseModel, ConfigDict, ValidationError

from core import execution
from core.shape import Shape
from infra import fs, git
from kernel import asked, launch, load

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "origin"
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")


class _PushEvent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")      # GitHub's event holds much more than this
    before: str = ""


class Unclear(Shape):
    """Which operations were asked could not be found out."""
    reason: str


def _before(path: str) -> str:
    text = fs.read(Path(path)) if path else ""
    try:
        return _PushEvent.model_validate_json(text if isinstance(text, str) else "").before
    except ValidationError:
        return ""


def _changed(root: Path, package: str, *revisions: str) -> tuple[str, ...] | git.Failed:
    """The paths of request files added or modified between two revisions: a deleted one asks for nothing."""
    r = git.call(root, "diff", "--name-only", "--diff-filter=AM", *revisions, "--", f"{package}/*/REQUEST.md")
    return r if isinstance(r, git.Failed) else tuple(r.stdout.split())


def operations_asked(root: Path, environ: Mapping[str, str], package: str) -> tuple[str, ...] | Unclear:
    if environ.get("GITHUB_EVENT_NAME") != "push":
        return asked.named(environ.get("INPUT_OP", ""))
    paths = _changed(root, package, _before(environ.get("GITHUB_EVENT_PATH", "")), environ.get("GITHUB_SHA", ""))
    if isinstance(paths, git.Failed):      # the before-sha cannot be diffed (a new branch, or too shallow a clone): the last commit alone
        paths = _changed(root, package, "HEAD~1", "HEAD")
    if isinstance(paths, git.Failed):
        return Unclear(reason=f"git could not tell which request files changed: {execution.git_said(paths)}")
    return asked.requested(paths, package)


def _request_of(root: Path, package: str, name: str) -> str:
    text = fs.read(root / package / name / "REQUEST.md")
    return asked.last_line(text) if isinstance(text, str) else ""


def _say(line: str, to_stderr: bool, summary: str | None) -> None:
    print(line, file=sys.stderr if to_stderr else sys.stdout)
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def main(environ: Mapping[str, str], root: Path = ROOT, package: str = "ops") -> int:
    """0 when nothing was asked or every run succeeded, 1 otherwise."""
    summary = environ.get("GITHUB_STEP_SUMMARY")
    names = operations_asked(root, environ, package)
    if isinstance(names, Unclear):
        print(f"kernel: {names.reason}", file=sys.stderr)
        return 1
    if missing := asked.without_operation(names, load.names(root, package)):
        print(f"kernel: {asked.complaint(missing, package)}", file=sys.stderr)
        return 1
    if not names:
        print("No request file was added or changed; nothing to run.")
        return 0
    for key, value in (("user.name", BOT[0]), ("user.email", BOT[1])):
        if isinstance(set_up := git.call(root, "config", key, value), git.Failed):
            print(f"kernel: git config {key} failed: {execution.git_said(set_up)}", file=sys.stderr)
            return 1
    ok = True
    for name in names:
        done = launch.launch(name, execution.Environment(root=str(root), remote=REMOTE, request=_request_of(root, package, name), operations=package))
        _say(done.line, done.on_stderr, summary)
        ok = ok and done.succeeded
    return 0 if ok else 1


if __name__ == "__main__":      # pragma: no cover  (reached only by running the file as a program)
    sys.path.insert(0, str(ROOT))
    sys.exit(main(os.environ))
