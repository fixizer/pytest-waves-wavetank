import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a():
    assert 0


def test_b():
    pathlib.Path("ran-b").touch()


@pytest.mark.wave("late")
def test_c():
    pathlib.Path("ran-c").touch()
