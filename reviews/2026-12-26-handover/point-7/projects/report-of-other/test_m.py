import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a():
    pass


def test_b():
    pass


@pytest.mark.wave("late")
def test_c():
    pathlib.Path("ran-c").touch()
