"""tools/push.py pushes only when it is run as a program: importing it must not start a push."""
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_importing_the_push_tool_starts_no_push(tmp_path: Path) -> None:
    marker = tmp_path / "git-was-called"
    stub = tmp_path / "git"
    stub.write_text(f"#!/bin/sh\necho called > {marker}\n")
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    env = {**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}
    done = subprocess.run([sys.executable, "-c", "import tools.push"], cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    assert not marker.exists()


def test_running_the_push_tool_pushes_and_returns_the_exit_code_of_git(tmp_path: Path) -> None:
    marker = tmp_path / "git-was-called"
    stub = tmp_path / "git"
    stub.write_text(f'#!/bin/sh\necho "$@" > {marker}\nexit 7\n')
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    env = {**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}
    done = subprocess.run([sys.executable, "tools/push.py"], cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert done.returncode == 7
    assert marker.read_text().strip() == "push origin HEAD"
