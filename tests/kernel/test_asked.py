from kernel import asked


def test_a_request_file_asks_for_its_operation_once_in_the_order_met() -> None:
    paths = ("ops/b/REQUEST.md", "ops/a/REQUEST.md", "ops/b/REQUEST.md")
    assert asked.requested(paths, "ops") == ("b", "a")


def test_a_path_that_is_not_a_request_file_of_an_operation_asks_for_nothing() -> None:
    paths = ("ops/a/run.py", "ops/a/runs/x/REQUEST.md", "ops/REQUEST.md", "other/a/REQUEST.md", "REQUEST.md")
    assert asked.requested(paths, "ops") == ()


def test_the_folder_of_the_operations_is_not_read_as_a_pattern() -> None:
    assert asked.requested(("opsX/a/REQUEST.md",), "ops") == () and asked.requested(("a.b/c/REQUEST.md",), "a.b") == ("c",) and asked.requested(("aXb/c/REQUEST.md",), "a.b") == ()


def test_a_name_given_by_hand_is_its_words() -> None:
    assert asked.named("one") == ("one",) and asked.named(" one  two ") == ("one", "two") and asked.named("") == ()


def test_the_names_without_an_operation_are_the_unknown_ones() -> None:
    assert asked.without_operation(("a", "x", "b", "y"), ("a", "b")) == ("x", "y") and asked.without_operation((), ("a",)) == ()


def test_the_complaint_names_each_missing_operation_plainly() -> None:
    assert asked.complaint(("x", "y"), "ops") == "no operation ops/x; no operation ops/y"


def test_the_request_is_the_last_line_as_tail_gives_it() -> None:
    assert asked.last_line("first\nsecond\n") == "second" and asked.last_line("only") == "only"
    assert asked.last_line("a\n\n") == "" and asked.last_line("") == ""
