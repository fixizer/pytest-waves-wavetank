import os
import pathlib

import pytest

pytestmark = pytest.mark.wave("setup")


def test_a1():
    pathlib.Path("ran-a1").touch()
    assert "FAIL" not in os.environ


def test_a2():
    pathlib.Path("ran-a2").touch()
