"""Effects: the one place a model is called: a fresh headless `claude -p`."""
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from typing import Callable, assert_never

from pydantic import BaseModel, ConfigDict, JsonValue, ValidationError

from ops.core.step import Settings


@dataclass(frozen=True)
class Reply:
    reply: str
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]
    session_id: str | None = None


@dataclass(frozen=True)
class CallFailed:
    error: str
    turns: int | None = None
    cost_usd: float | None = None


def available() -> bool:
    """A model can be called here: the command is installed and a token is set."""
    return bool(shutil.which("claude") and os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"))


class CliOutput(BaseModel):
    """What `claude -p --output-format json` prints; the fields read here, the rest ignored."""
    model_config = ConfigDict(frozen=True, extra="ignore")
    result: str | None = None
    is_error: bool = False
    num_turns: int | None = None
    total_cost_usd: float | None = None
    modelUsage: dict[str, JsonValue] = {}      # a dictionary because the CLI's own JSON is one; its keys are model names
    session_id: str | None = None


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
        out = CliOutput.model_validate_json(r.stdout)
    except ValidationError:
        return CallFailed((r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}")
    if out.is_error:
        return CallFailed((out.result or "")[:300], out.num_turns, out.total_cost_usd)
    return Reply(out.result or "", out.num_turns, out.total_cost_usd, tuple(sorted(out.modelUsage)), out.session_id)


def call_for(settings: Settings, text: str, repo: str | None) -> Reply | CallFailed:
    """The model call of a step: the step's settings, in the repository when it asks for that."""
    match settings.cwd:
        case "repo":
            where = repo
        case "empty":
            where = None
        case _:
            assert_never(settings.cwd)
    return call(text, settings.model, settings.tools, settings.max_turns, settings.system, where, timeout=1800)
