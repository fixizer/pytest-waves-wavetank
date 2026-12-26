import pathlib

import pytest

pytestmark = pytest.mark.wave("setup")


def test_a1():
    pathlib.Path("ran-a1").touch()


def test_a2():
    pathlib.Path("ran-a2").touch()
