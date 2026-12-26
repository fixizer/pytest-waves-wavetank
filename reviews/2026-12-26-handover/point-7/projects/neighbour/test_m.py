import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a1():
    pass


@pytest.mark.wave("setup")
def test_a2():
    pass


def test_b1():
    pathlib.Path("ran-b1").touch()


def test_b2():
    pathlib.Path("ran-b2").touch()
