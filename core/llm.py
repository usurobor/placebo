"""Effects: ask a model for one result in a set form: call it, read the reply as the form, check it, and ask again once with the reason."""
import json
from pathlib import Path
from typing import Callable, Generic, TypeVar, assert_never

from pydantic import ValidationError

from core import execution
from core.shape import Shape, explain
from infra import claude

T = TypeVar("T", bound=Shape)

REPLY_RULE = "## Your reply\n\nOne JSON value of the shape above, and nothing else: no code fence, no text before or after it."


class Answer(Shape, Generic[T]):
    value: T
    attempts: int      # calls made
    cost_usd: float | None      # the sum of the costs that are known; None when none is
    turns: int | None
    models: tuple[str, ...]


class Failure(Shape):
    reason: str
    attempts: int
    cost_usd: float | None


def describe(output: type[Shape], example: Shape | None = None) -> str:
    """The text that tells a model the form of its reply: the schema, one valid example when given, and the rule about the reply."""
    shape = f"JSON Schema of the reply:\n\n```json\n{json.dumps(output.model_json_schema(), indent=1)}\n```"
    if example is None:
        return f"## Shape (JSON)\n\n{shape}\n\n{REPLY_RULE}"
    return f"## Shape and one valid example (JSON)\n\n{shape}\n\nOne valid reply:\n\n```json\n{example.model_dump_json(indent=1)}\n```\n\n{REPLY_RULE}"


def retry_prompt(prompt: str, reason: str) -> str:
    return prompt + f"\n\n## Your previous reply was rejected\n\n{reason}\n\nReturn the corrected JSON value only."


def failure_of(outcome: claude.Outcome) -> str | None:
    """Why a call that did not answer is the end of the matter; None for an answer."""
    match outcome:
        case claude.Answered():
            return None
        case claude.ReportedError(message=m, kind=k):
            return f"the model's command reported an error ({k or 'no kind'}): {m or 'no message'}"
        case claude.TimedOut(seconds=s):
            return f"the call timed out after {s} seconds"
        case claude.ProcessFailure(detail=d):
            return f"the command failed: {d}"
        case claude.InvalidResponse(detail=d):
            return f"the command's response is invalid: {d}"
        case _ as never:      # pragma: no cover  (the type checker proves this unreachable: every outcome is matched above)
            assert_never(never)


def read_reply(text: str, output: type[T]) -> T | str:
    try:
        return output.model_validate_json(text, strict=True)
    except ValidationError as e:
        return explain(e)


def known_sum(xs: list[float | None]) -> float | None:
    known = [x for x in xs if x is not None]
    return sum(known) if known else None


def generate(prompt: str, *, output: type[T], model: str, check: Callable[[T], str | None] | None = None, tools: tuple[str, ...] = (), max_turns: int = 1,
             system: str | None = None, in_repo: bool = False, attempts: int = 2, timeout: int = 1800) -> Answer[T] | Failure:
    """One call per attempt. The first sends `prompt` exactly as given. Only a reply that does not fit `output` or that `check` refuses is asked for again;
    any other end of a call (an error, a timeout, a failed process, an invalid response) is a Failure at once."""
    cwd = execution.current().root if in_repo else None
    receipts: list[claude.Receipt] = []
    reason = "no call was made"
    for n in range(1, attempts + 1):
        receipt = claude.run(claude.Request(prompt=prompt if n == 1 else retry_prompt(prompt, reason), model=model, tools=tools, max_turns=max_turns,
                                            system=system, cwd=cwd, timeout=timeout))
        receipts.append(receipt)
        execution.note(execution.CalledEntry(receipt=receipt, attempt=n))
        cost = known_sum([r.cost_usd for r in receipts])
        if (why := failure_of(receipt.outcome)) is not None:
            return Failure(reason=why, attempts=n, cost_usd=cost)
        assert isinstance(receipt.outcome, claude.Answered)
        value = read_reply(receipt.outcome.text, output)
        refused = value if isinstance(value, str) else check(value) if check else None
        if refused is None and not isinstance(value, str):
            execution.note(execution.AcceptedEntry())
            turns = known_sum([None if r.turns is None else float(r.turns) for r in receipts])
            return Answer(value=value, attempts=n, cost_usd=cost, turns=None if turns is None else int(turns),
                          models=tuple(sorted({m for r in receipts for m in r.models})))
        reason = refused or "the reply was refused"
        execution.note(execution.RejectedEntry(reason=reason))
    return Failure(reason=reason, attempts=attempts, cost_usd=known_sum([r.cost_usd for r in receipts]))
