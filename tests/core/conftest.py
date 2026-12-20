import pytest

from core import execution


@pytest.fixture(autouse=True)
def no_execution_is_current() -> None:
    execution._current.set(None)
