import json
import pathlib
from unittest.mock import create_autospec

import pytest
from pydantic import ConfigDict

from core import _execution as execution, _llm as llm
from core._llm import Answer, Failed
from base.shape import Invalid, Shape
from infra import claude

import captured
from conftest import make_repo


class Item(Shape):
    n: int
    name: str


REAL_RUN = claude.run      # the real function, kept so that each stand-in is made from it and not from an earlier stand-in
GOOD = '{"n": 1, "name": "a"}'
GOOD2 = '{"n": 2, "name": "b"}'


def calls(monkeypatch: pytest.MonkeyPatch, *receipts: claude.Receipt) -> object:
    stub = create_autospec(REAL_RUN, side_effect=list(receipts))
    monkeypatch.setattr(claude, "run", stub)
    return stub


def run_in(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path)
    def op(this: execution.Execution) -> execution.Succeeded:
        raise execution.Fault("x")
    life = execution._Life(execution.Environment(root=str(tmp_path), remote=None), lambda name: op)
    execution._begin_the_run(life, execution._Said(request=execution._Request(path="ops/op/requests/a.md", operation="op", text="")))      # begins the run and calls an operation that does nothing
    execution._state.set(execution.State.RUNNING)


def sent(stub: object) -> list[claude.Request]:
    return [c.args[0] for c in stub.call_args_list]  # type: ignore[attr-defined]


def kinds() -> list[str]:
    return [e.kind for e in execution._entries()]


def test_a_good_reply_on_the_first_call_is_accepted_and_the_prompt_is_sent_byte_for_byte(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, captured.answered(GOOD))
    prompt = "  Question?\r\n\n\ttrailing space \n"
    result = llm.generate(prompt, output=Item, model="haiku")
    assert isinstance(result, Answer) and result.value == Item(n=1, name="a") and result.attempts == 1
    assert (result.cost_usd, result.turns, result.models) == (0.25, 1, ("claude-haiku-5-5",))
    assert sent(stub) == [claude.Request(prompt=prompt, model="haiku", timeout=1800)]
    assert kinds() == ["started", "called", "accepted"]


def test_a_reply_that_is_not_json_then_a_good_one_asks_again_with_the_reason(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    first, second = captured.answered("here you go: " + GOOD), captured.answered(GOOD2)
    stub = calls(monkeypatch, first, second)
    result = llm.generate("ask", output=Item, model="m")
    assert isinstance(result, Answer) and result.value == Item(n=2, name="b") and result.attempts == 2
    p1, p2 = (r.prompt for r in sent(stub))
    reason = execution._entries()[2].reason  # type: ignore[union-attr]
    assert p1 == "ask" and p2 == f"ask\n\n## Your previous reply was rejected\n\n{reason}\n\nReturn the corrected JSON value only."
    assert "not one JSON value" in reason
    assert kinds() == ["started", "called", "rejected", "called", "accepted"]
    called = [e for e in execution._entries() if isinstance(e, execution.CalledEntry)]
    assert [(c.attempt, c.receipt) for c in called] == [(1, first), (2, second)]


def test_a_reply_that_does_not_fit_the_shape_is_rejected_with_the_shape_reason(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    calls(monkeypatch, captured.answered('{"n": "1", "name": "a"}'), captured.answered('{"n": 1, "name": "a", "extra": 1}'))
    result = llm.generate("ask", output=Item, model="m")
    assert isinstance(result, Failed) and "extra" in result.reason and result.attempts == 2


def test_a_string_where_a_number_is_required_is_refused_even_by_a_shape_that_is_not_strict(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    class Lax(Item):
        model_config = ConfigDict(strict=False)

    run_in(tmp_path)
    calls(monkeypatch, captured.answered('{"n": "1", "name": "a"}'), captured.answered('{"n": "1", "name": "a"}'))
    result = llm.generate("ask", output=Lax, model="m")
    assert isinstance(result, Failed) and "`n`" in result.reason and '"1"' in result.reason


def test_check_refusing_every_attempt_gives_failure_with_the_last_reason(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, captured.answered(GOOD, cost=0.1), captured.answered(GOOD2, cost=0.2))
    seen: list[Item] = []

    def check(v: Item) -> str | None:
        seen.append(v)
        return f"no {v.n}"

    result = llm.generate("ask", output=Item, model="m", check=check)
    assert isinstance(result, Failed) and (result.reason, result.attempts) == ("no 2", 2) and result.cost_usd == pytest.approx(0.3)
    assert seen == [Item(n=1, name="a"), Item(n=2, name="b")]
    assert sent(stub)[1].prompt.endswith("## Your previous reply was rejected\n\nno 1\n\nReturn the corrected JSON value only.")
    assert kinds() == ["started", "called", "rejected", "called", "rejected"]


def test_check_accepting_gives_the_answer(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    calls(monkeypatch, captured.answered(GOOD))
    assert isinstance(llm.generate("ask", output=Item, model="m", check=lambda v: None), Answer)


def test_attempts_is_the_most_calls_made(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, *[captured.answered("no")] * 3)
    result = llm.generate("ask", output=Item, model="m", attempts=3)
    assert isinstance(result, Failed) and result.attempts == 3 and stub.call_count == 3  # type: ignore[attr-defined]


@pytest.mark.parametrize("receipt, word", [
    (captured.capture("bad-model"), "no-such-model-xyz"),
    (captured.capture("max-turns"), "error_max_turns"),
    (captured.timed_out(), "timed out"),
    (captured.capture("bad-flag"), "--no-such-flag"),
    (captured.receipt_of(0, "{}", ""), "no text `result`"),
])
def test_any_other_outcome_ends_it_at_once_with_failure_after_one_call(receipt: claude.Receipt, word: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, receipt, captured.answered(GOOD))
    result = llm.generate("ask", output=Item, model="m")
    assert isinstance(result, Failed) and result.attempts == 1 and word in result.reason
    assert stub.call_count == 1  # type: ignore[attr-defined]
    assert kinds() == ["started", "called"]


def test_cost_is_the_sum_of_the_known_costs_and_none_when_none_is_known(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    calls(monkeypatch, captured.answered("no", cost=None), captured.answered(GOOD, cost=0.5))
    a = llm.generate("ask", output=Item, model="m")
    assert isinstance(a, Answer) and a.cost_usd == 0.5
    calls(monkeypatch, captured.answered("no", cost=None), captured.answered(GOOD, cost=None))
    b = llm.generate("ask", output=Item, model="m")
    assert isinstance(b, Answer) and b.cost_usd is None
    calls(monkeypatch, captured.capture("bad-flag"))
    f = llm.generate("ask", output=Item, model="m")
    assert isinstance(f, Failed) and f.cost_usd is None


def test_turns_are_the_sum_of_the_known_turns_and_none_when_the_command_reported_none(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    no_turns = {"turns": None}
    calls(monkeypatch, captured.answered("no").model_copy(update=no_turns), captured.answered(GOOD))
    some = llm.generate("ask", output=Item, model="m")
    assert isinstance(some, Answer) and some.turns == 1
    calls(monkeypatch, captured.answered("no").model_copy(update=no_turns), captured.answered(GOOD).model_copy(update=no_turns))
    none = llm.generate("ask", output=Item, model="m")
    assert isinstance(none, Answer) and none.turns is None


def test_a_failed_call_that_still_cost_something_is_counted(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    calls(monkeypatch, captured.capture("max-turns"))
    f = llm.generate("ask", output=Item, model="m")
    assert isinstance(f, Failed) and f.cost_usd == 0.00072613


def test_may_read_files_gives_the_model_three_read_tools_and_the_repository_as_its_folder(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, captured.answered(GOOD), captured.answered(GOOD))
    llm.generate("ask", output=Item, model="m")
    llm.generate("ask", output=Item, model="m", may_read_files=True)
    assert [(r.tools, r.cwd) for r in sent(stub)] == [((), None), (("Read", "Glob", "Grep"), str(tmp_path))]


def test_the_other_settings_reach_the_request(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_in(tmp_path)
    stub = calls(monkeypatch, captured.answered(GOOD))
    llm.generate("ask", output=Item, model="opus", max_turns=7, system="sys", timeout=99)
    assert sent(stub) == [claude.Request(prompt="ask", model="opus", max_turns=7, system="sys", cwd=None, timeout=99)]


def test_generate_without_a_started_execution_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    calls(monkeypatch, captured.answered(GOOD))
    with pytest.raises(LookupError, match="must begin"):
        llm.generate("ask", output=Item, model="m")


def test_describe_is_what_legacy_shows_a_model_with_and_without_an_example() -> None:
    from legacy.shapes import wire_of
    from legacy.step import build_input
    ex = Item(n=3, name="z")
    for example in (None, ex):
        legacy = build_input("", wire_of(Item, example).shown(), (), "")
        assert legacy.startswith("\n\n")
        assert llm.describe(Item, example) == legacy[2:]
    assert llm.describe(Item).endswith("One JSON value of the shape above, and nothing else: no code fence, no text before or after it.")


class Many(Shape):
    xs: tuple[int, ...]


def told(shape: type[Shape], reply: str) -> list[str]:
    """What the model is told about a reply that does not fit the shape, one line each."""
    try:
        shape.model_validate_json(reply, strict=True)
    except Invalid as e:
        return llm.explain(e).split("\n")
    raise AssertionError("the reply fits")


def test_the_model_is_told_where_each_problem_is_what_is_wrong_and_what_it_sent_there() -> None:
    assert told(Item, '{"n": "1", "name": "a"}') == ["the reply does not fit the shape:", '- `n`: Input should be a valid integer (got "1")']
    assert told(Item, "[]") == ["the reply does not fit the shape:", "- `(the whole reply)`: Input should be an object (got [])"]
    assert sorted(told(Item, '{"name": "a", "z": 1}')[1:]) == ["- `n`: Field required", "- `z`: Extra inputs are not permitted"]      # a field that is missing or not allowed is not quoted back; the library orders the two differently from one version to the next


def test_what_the_model_sent_is_quoted_back_in_at_most_80_characters_with_its_letters_as_they_were() -> None:
    sent = "я" * 100
    line = told(Item, json.dumps({"n": 1, "name": [sent]}, ensure_ascii=False))[1]
    assert line == f'- `name`: Input should be a valid string (got ["{"я" * 78})'      # 80 characters of the value's JSON text: the bracket, the quote and 78 letters


def test_the_model_is_told_of_the_first_30_problems_only() -> None:
    lines = told(Many, json.dumps({"xs": ["a"] * 40}))
    assert len(lines) == 31 and lines[1].startswith("- `xs.0`") and lines[30].startswith("- `xs.29`")
