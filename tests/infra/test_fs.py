import pathlib

import pytest

from infra import fs
from infra.fs import Missing, NotText


@pytest.mark.parametrize("text", ["plain\n", "no trailing newline", "", "ünïcode ✓ 日本語\n", "a\r\nb\r\n", "\n\n"])
def test_write_then_read_gives_the_same_text_byte_for_byte(tmp_path: pathlib.Path, text: str) -> None:
    p = tmp_path / "f.txt"
    fs.write(p, text)
    assert fs.read(p) == text and p.read_bytes() == text.encode("utf-8")


def test_read_of_a_missing_file_is_missing(tmp_path: pathlib.Path) -> None:
    assert fs.read(tmp_path / "nope") == Missing()


def test_write_makes_the_folders_it_needs(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "a" / "b" / "c.txt"
    fs.write(p, "x")
    assert fs.read(p) == "x"


def test_write_replaces_and_leaves_no_temporary_file(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "f.txt"
    fs.write(p, "one")
    fs.write(p, "two")
    assert fs.read(p) == "two" and [q.name for q in tmp_path.iterdir()] == ["f.txt"]


def test_write_that_fails_leaves_the_old_file_and_no_temporary_file(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "f.txt"
    fs.write(p, "old")
    with pytest.raises(UnicodeEncodeError):
        fs.write(p, "\ud800")      # cannot be encoded
    assert fs.read(p) == "old" and [q.name for q in tmp_path.iterdir()] == ["f.txt"]


def test_remove_deletes_and_a_missing_file_is_fine(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "f.txt"
    fs.write(p, "x")
    fs.remove(p)
    assert not p.exists()
    fs.remove(p)
    fs.remove(tmp_path / "no" / "such" / "file")


def test_exists(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "f.txt"
    assert not fs.exists(p)
    fs.write(p, "")
    assert fs.exists(p)


def test_read_of_bytes_that_are_not_utf8_is_not_text_not_raised(tmp_path: pathlib.Path) -> None:
    p = tmp_path / "b.bin"
    p.write_bytes(b"\xff\xfe\x00\x80")
    assert fs.read(p) == NotText()


def test_read_of_a_folder_is_missing(tmp_path: pathlib.Path) -> None:
    assert fs.read(tmp_path) == Missing()


def test_write_that_fails_after_the_data_is_ready_leaves_no_temporary_file_and_raises(tmp_path: pathlib.Path) -> None:
    target = tmp_path / "taken"
    target.mkdir()      # a folder cannot be replaced by a file
    with pytest.raises(OSError):
        fs.write(target, "x")
    assert [q.name for q in tmp_path.iterdir()] == ["taken"] and target.is_dir()
