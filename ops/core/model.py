"""The one place a model is called: a fresh headless `claude -p`."""
import json
import subprocess
import tempfile
from dataclasses import dataclass
from typing import Callable

from ops.core.step import Settings


@dataclass(frozen=True)
class Reply:
    text: str
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]
    session_id: str | None = None


@dataclass(frozen=True)
class CallFailed:
    error: str
    turns: int | None = None
    cost_usd: float | None = None


Model = Callable[[Settings, str, str | None], Reply | CallFailed]      # settings, prompt, working folder of the repository


def call(text: str, model: str, tools: tuple[str, ...] = (), max_turns: int = 1, system: str | None = None, cwd: str | None = None,
         resume: str | None = None, persist: bool = False, timeout: int = 600) -> Reply | CallFailed:
    """A fresh `claude -p`. With no `cwd` it runs in an empty folder, so a model with no tools sees no project files.
    `resume` continues a session, which needs persist=True on the first call."""
    cmd = ["claude", "-p", text, "--model", model, "--max-turns", str(max_turns), "--output-format", "json",
           "--tools", ",".join(tools), "--disallowedTools", "mcp__*", "--disable-slash-commands"]
    if not persist:
        cmd.append("--no-session-persistence")
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    if system:
        cmd += ["--system-prompt", system]
    if resume:
        cmd += ["--resume", resume]
    with tempfile.TemporaryDirectory() as empty:
        try:
            r = subprocess.run(cmd, cwd=cwd or empty, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return CallFailed(f"timed out after {timeout} s")
    try:
        out = json.loads(r.stdout)
    except ValueError:
        return CallFailed((r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}")
    if out.get("is_error"):
        return CallFailed(str(out.get("result", ""))[:300], out.get("num_turns"), out.get("total_cost_usd"))
    return Reply(out.get("result", ""), out.get("num_turns"), out.get("total_cost_usd"), tuple(sorted(out.get("modelUsage", {}))), out.get("session_id"))


def claude(text: str, model: str, tools: list[str] | tuple[str, ...] = (), max_turns: int = 1, system: str | None = None, cwd: str | None = None,
           resume: str | None = None, persist: bool = False, timeout: int = 600) -> dict[str, object]:
    """`call` for the older run scripts, which read the result as a dictionary: {"reply", "turns", "cost_usd", "models", "session_id"} or {"error", ...}."""
    r = call(text, model, tuple(tools), max_turns, system, cwd, resume, persist, timeout)
    if isinstance(r, CallFailed):
        return {"error": r.error, "turns": r.turns, "cost_usd": r.cost_usd}
    return {"reply": r.text, "turns": r.turns, "cost_usd": r.cost_usd, "models": list(r.models), "session_id": r.session_id}


def call_for(settings: Settings, text: str, repo: str | None) -> Reply | CallFailed:
    """The model call of a step: the step's settings, in the repository when it asks for that."""
    return call(text, settings.model, settings.tools, settings.max_turns, settings.system, repo if settings.cwd == "repo" else None, timeout=1800)
