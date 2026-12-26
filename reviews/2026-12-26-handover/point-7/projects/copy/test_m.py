import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a():
    pass


@pytest.mark.wave("setup")
def test_a2():
    pathlib.Path("ran-a2").touch()
    assert 0


def test_b():
    pathlib.Path("ran-b").touch()
