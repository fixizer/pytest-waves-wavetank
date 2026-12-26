import os
import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a():
    """creates the database"""
    assert os.environ["WHAT"] == "report"


def test_b():
    pathlib.Path("ran-b").touch()
