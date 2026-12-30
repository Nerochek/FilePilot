from pathlib import Path

import pytest

import constants

ICONS = Path(__file__).parent.parent / "icons"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_all_icons_exist(mode):
    files = {path.stem for path in (ICONS / mode).glob("*.png")}

    assert files == set(constants.ICON_NAMES)
