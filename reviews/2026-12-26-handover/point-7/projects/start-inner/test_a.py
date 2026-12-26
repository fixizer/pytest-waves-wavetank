import pathlib
import pytest

pytestmark = pytest.mark.wave("setup")


def test_a():
    pass


def test_b():
    pathlib.Path("ran-test_b").touch()
