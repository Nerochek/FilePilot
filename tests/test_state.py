import pytest

from state import AppState


def test_unknown_field_is_rejected():
    state = AppState()

    with pytest.raises(AttributeError):
        state.selcted_item = "a.txt"  # typo on purpose
