import pathlib
import pytest


@pytest.mark.wave("setup")
def test_a():
    assert 0


def test_b():
    pathlib.Path("ran-test_b").touch()
