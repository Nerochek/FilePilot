import pytest

import func


class FakeEntry:
    """Подделка поля поиска: умеет только отдавать текст."""

    def __init__(self, text):
        self.text = text

    def get(self):
        return self.text


class FakeItems:
    """Подделка таблицы файлов: в ней всегда что-то выделено."""

    def focus(self):
        return "I001"


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    """Временная папка, которая становится текущей на время теста."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_search_ignores_case(workdir, monkeypatch):
    for name in ("Report.txt", "my_report.doc", "photo.png"):
        (workdir / name).touch()
    shown = []
    monkeypatch.setitem(func.callbacks, "refresh", shown.extend)

    func.search(FakeEntry("REPORT"), None)

    assert sorted(shown) == ["Report.txt", "my_report.doc"]


def test_delete_file(workdir, monkeypatch):
    (workdir / "old.txt").touch()
    (workdir / "keep.txt").touch()
    monkeypatch.setattr(func.state, "selected_item", "old.txt")

    func.del_file()

    assert [p.name for p in workdir.iterdir()] == ["keep.txt"]


def test_delete_directory_with_content(workdir, monkeypatch):
    (workdir / "folder").mkdir()
    (workdir / "folder" / "inner.txt").touch()
    monkeypatch.setattr(func.state, "selected_item", "folder")

    func.del_file()

    assert not (workdir / "folder").exists()


@pytest.fixture
def copy_and_paste(workdir, monkeypatch):
    """Копирует элемент из source и вставляет его в target."""
    source = workdir / "source"
    target = workdir / "target"
    source.mkdir()
    target.mkdir()
    monkeypatch.setattr(func.state, "src", "")
    monkeypatch.setattr(func.state, "items", FakeItems(), raising=False)
    # вместо окна «идёт копирование» просто ждём завершения потока
    monkeypatch.setitem(func.callbacks, "paste_popup", lambda thread: thread.join())

    def run(name):
        monkeypatch.setattr(func.state, "selected_item", name)
        monkeypatch.chdir(source)
        func.copy()
        monkeypatch.chdir(target)
        func.paste()

    return source, target, run


def test_copy_file(copy_and_paste):
    source, target, run = copy_and_paste
    (source / "note.txt").write_text("hello")

    run("note.txt")

    assert (target / "note.txt").read_text() == "hello"
    assert (source / "note.txt").exists()


def test_copy_directory(copy_and_paste):
    source, target, run = copy_and_paste
    (source / "docs").mkdir()
    (source / "docs" / "a.txt").write_text("hello")

    run("docs")

    assert (target / "docs" / "a.txt").read_text() == "hello"