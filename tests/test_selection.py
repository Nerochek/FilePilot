import pytest

import func


class FakeTable:
    """Three rows; row 2 has the focus."""

    rows = ["1", "2", "3"]

    def __init__(self, focused="2"):
        self.focused = focused
        self.selected = None

    def focus(self, iid=None):
        if iid is None:
            return self.focused
        self.focused = iid

    def next(self, iid):
        index = self.rows.index(iid) + 1
        return self.rows[index] if index < len(self.rows) else ""

    def prev(self, iid):
        index = self.rows.index(iid)
        return self.rows[index - 1] if index > 0 else ""

    def selection_set(self, iid):
        self.selected = iid

    def item(self, iid):
        return {"values": ["file" + iid]}

    def identify_row(self, y):
        return y


class FakeEvent:
    def __init__(self, y):
        self.y = y


@pytest.fixture
def make_table(monkeypatch):
    def make(focused):
        table = FakeTable(focused)
        monkeypatch.setattr(func.state, "items", table, raising=False)
        monkeypatch.setattr(func.state, "selected_item", "old")
        return table

    return make


@pytest.mark.parametrize(
    "key, focused, row, name",
    [
        (func.up_key, "2", "1", "file1"),
        (func.down_key, "2", "3", "file3"),
        (func.up_key, "1", None, "old"),
        (func.down_key, "3", None, "old"),
    ],
)
def test_arrow_keys(make_table, key, focused, row, name):
    table = make_table(focused)

    key(None)

    assert table.selected == row
    assert func.state.selected_item == name
    assert table.focused == focused


@pytest.mark.parametrize(
    "clicked, row, focused, name",
    [("3", "3", "3", "file3"), ("", None, "2", "old")],
)
def test_click(make_table, clicked, row, focused, name):
    table = make_table("2")

    func.select_item(FakeEvent(clicked))

    assert table.selected == row
    assert table.focused == focused
    assert func.state.selected_item == name