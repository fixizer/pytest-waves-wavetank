import pathlib

import pytest

ATTEMPTS = []


@pytest.mark.wave("setup")
def test_a():
    ATTEMPTS.append(1)
    assert len(ATTEMPTS) == 3


def test_b():
    pathlib.Path("ran-b").touch()
