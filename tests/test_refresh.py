"""What the window shows after refresh, and paste with nothing copied."""

import os
from datetime import datetime

import pytest

import func
import ui


class FakeWidget:
    def __init__(self):
        self.text = None

    def config(self, text, **options):
        self.text = text

    def pack(self, **options):
        pass


class FakeTable(FakeWidget):
    def __init__(self):
        super().__init__()
        self.rows = ["old row"]
        self.images = []

    def get_children(self):
        return list(self.rows)

    def delete(self, row):
        self.rows.remove(row)

    def insert(self, parent, index, values, image):
        self.rows.insert(index, tuple(values))
        self.images.append(image)


@pytest.fixture
def window(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(ui.state, "items", FakeTable())
    monkeypatch.setattr(ui.state, "cwd_label", FakeWidget())
    monkeypatch.setattr(ui.state, "footer", FakeWidget())
    monkeypatch.setitem(ui.state.icons, "File-icon", "file")
    monkeypatch.setitem(ui.state.icons, "Folder-icon", "folder")

    time = datetime(2025, 1, 15, 10, 30).timestamp()
    (tmp_path / "big.txt").write_bytes(b"x" * 1024 * 300)
    (tmp_path / "docs").mkdir()
    (tmp_path / "small").write_bytes(b"x" * 10)
    for name in ("big.txt", "docs", "small"):
        os.utime(tmp_path / name, (time, time))
    return ui.state


def test_refresh_shows_folder(window):
    ui.refresh([])

    assert sorted(window.items.rows) == [
        ("big.txt", "15-01-2025 10:30", "TXT file", "300 KB"),
        ("docs", "15-01-2025 10:30", "Directory", ""),
        ("small", "15-01-2025 10:30", "Unknown file", "0 KB"),
    ]
    assert sorted(window.items.images) == ["file", "file", "folder"]
    assert window.footer.text == " 3 items | 0.3 MB Total"
    assert window.cwd_label.text == " " + os.getcwd().replace("\\", "  >  ")


def test_refresh_shows_only_found_files(window):
    ui.refresh(["small"])

    assert [row[0] for row in window.items.rows] == ["small"]
    assert window.file_names == ["small"]
    assert window.footer.text == " 1 items | 0.0 MB Total"


def test_paste_without_copy(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(func.state, "src", "")
    pasted = []
    monkeypatch.setitem(func.callbacks, "paste_popup", pasted.append)

    func.paste()

    assert pasted == []
    assert list(tmp_path.iterdir()) == []
