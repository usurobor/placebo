from core import _trail as trail

TABLE = """# Trail of failures

| Property | How it failed |
|---|---|
| linked | Said there was no link. |
| outcome first | Showed a table first. |
| lone |
text | more
|  | a row whose property is empty |

"""


def test_the_properties_are_the_first_column_of_the_rows_of_the_table() -> None:
    assert trail.properties(TABLE) == frozenset({"linked", "outcome first", "lone"})


def test_a_row_of_a_property_named_property_or_of_dashes_is_not_a_property_but_the_header_and_separator() -> None:
    assert trail.properties("| Property | How it failed |\n|---|---|\n") == frozenset()
    assert trail.properties("| a | b |\n| - | - |\n| --- | --- |\n") == frozenset({"a"})
