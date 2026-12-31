"""How the program currently behaves when a file operation fails."""

import os

import pytest

import func
import ui


class FakeWidget:
    """Label or footer: accepts any settings and does nothing."""

    def config(self, **options):
        pass

    def pack(self, **options):
        pass


class FakeTable(FakeWidget):
    """Table with one selected row that remembers inserted rows."""

    def __init__(self, name=None):
        self.name = name
        self.rows = []

    def focus(self):
        return "I001"

    def selection(self):
        return ["I001"]

    def item(self, iid):
        return {"values": [self.name]}

    def get_children(self):
        return []

    def insert(self, parent, index, values, image):
        self.rows.append(values[0])


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    folder = tmp_path / "work"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


@pytest.fixture
def no_refresh(monkeypatch):
    monkeypatch.setattr(ui, "refresh", lambda names: None)
    monkeypatch.setitem(func.callbacks, "refresh", lambda names: None)


def select(monkeypatch, name):
    monkeypatch.setattr(func.state, "items", FakeTable(name), raising=False)
    monkeypatch.setattr(func.state, "selected_item", name)


def answer(monkeypatch, text):
    monkeypatch.setattr(ui.Querybox, "get_string", lambda **options: text)


def test_forward_without_history(workdir, monkeypatch, no_refresh):
    monkeypatch.setattr(func.state, "last_directory", "")

    func.go_forward()

    assert os.getcwd() == str(workdir)


def test_open_missing_item(workdir, monkeypatch, no_refresh):
    select(monkeypatch, "missing")
    monkeypatch.setattr(os, "startfile", os.stat, raising=False)

    func.on_double_click()

    # Known defect, kept on purpose: the program moves to the parent folder.
    assert os.getcwd() == str(workdir.parent)


def test_new_file_with_taken_name(workdir, monkeypatch, no_refresh):
    (workdir / "a.txt").write_text("hello")
    answer(monkeypatch, "a.txt")

    ui.new_file_popup()

    assert (workdir / "a.txt").read_text() == "hello"


def test_new_directory_with_taken_name(workdir, monkeypatch, no_refresh):
    (workdir / "docs").mkdir()
    (workdir / "docs" / "a.txt").touch()
    answer(monkeypatch, "docs")

    ui.new_dir_popup()

    assert (workdir / "docs" / "a.txt").exists()


@pytest.mark.parametrize("new_name", ["taken", None])
def test_failed_rename(workdir, monkeypatch, no_refresh, new_name):
    (workdir / "a.txt").touch()
    (workdir / "taken").mkdir()
    select(monkeypatch, "a.txt")
    answer(monkeypatch, new_name)

    ui.rename_popup()

    assert (workdir / "a.txt").exists()


def test_rename_item_with_numeric_name(workdir, monkeypatch, no_refresh):
    (workdir / "123").touch()
    select(monkeypatch, 123)  # Tkinter turns the text "123" into a number
    answer(monkeypatch, "new")

    ui.rename_popup()

    # Known defect, kept on purpose: such items cannot be renamed.
    assert (workdir / "123").exists()


def test_paste_directory_with_taken_name(workdir, monkeypatch):
    (workdir / "docs").mkdir()
    monkeypatch.setattr(func.state, "src", str(workdir / "docs"))
    pasted = []
    monkeypatch.setitem(func.callbacks, "paste_popup", pasted.append)

    func.paste()

    assert pasted == []


@pytest.mark.parametrize("error", [PermissionError, ValueError])
def test_refresh_with_unreadable_file(workdir, monkeypatch, error):
    for name in ("a.txt", "b.txt", "c.txt"):
        (workdir / name).touch()
    table = FakeTable()
    monkeypatch.setattr(ui.state, "items", table, raising=False)
    monkeypatch.setattr(ui.state, "cwd_label", FakeWidget(), raising=False)
    monkeypatch.setattr(ui.state, "footer", FakeWidget(), raising=False)
    monkeypatch.setitem(ui.state.icons, "File-icon", None)
    real_getmtime = os.path.getmtime

    def getmtime(path):
        if path == "b.txt":
            raise error("cannot read " + path)
        return real_getmtime(path)

    monkeypatch.setattr(os.path, "getmtime", getmtime)

    ui.refresh(["a.txt", "b.txt", "c.txt"])

    # Known defect, kept on purpose: files after the unreadable one are lost.
    assert table.rows == ["a.txt"]
