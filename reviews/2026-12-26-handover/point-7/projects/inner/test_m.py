import pathlib

import pytest


@pytest.mark.wave("setup")
@pytest.mark.wave_group("first")
def test_first():
    pass


@pytest.mark.wave("setup")
@pytest.mark.wave_group("second", stop_on_failure=True)
def test_a():
    assert 0


@pytest.mark.wave("setup")
@pytest.mark.wave_group("second", stop_on_failure=True)
def test_a2():
    pathlib.Path("ran-a2").touch()


def test_b():
    pathlib.Path("ran-b").touch()
