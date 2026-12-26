import pathlib

import pytest


@pytest.mark.wave("late")
def test_c():
    pathlib.Path("ran-c").touch()
