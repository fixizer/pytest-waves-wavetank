import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a():
    pathlib.Path("ran-a").touch()


def test_b():
    pathlib.Path("ran-b").touch()
