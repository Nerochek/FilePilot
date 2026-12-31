import pytest

import ext


@pytest.mark.parametrize(
    "name, expected",
    [
        ("photo.png", "PNG file"),
        ("archive.tar.gz", "GZ file"),
        ("README", "Unknown file"),
        (".gitignore", "Unknown file"),
    ],
)
def test_file_type(tmp_path, monkeypatch, name, expected):
    monkeypatch.chdir(tmp_path)
    (tmp_path / name).touch()

    assert ext.get_file_type(name) == expected


def test_directory_type(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "folder.txt").mkdir()

    assert ext.get_file_type("folder.txt") == "Directory"
