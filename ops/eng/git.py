"""Effects: git, run in a repository."""
import pathlib
import subprocess


def run(root: pathlib.Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, input=stdin)


def git(root: pathlib.Path, *args: str, stdin: str | None = None) -> str:
    r = run(root, *args, stdin=stdin)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout
