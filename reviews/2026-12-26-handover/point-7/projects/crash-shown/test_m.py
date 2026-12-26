import os
import pathlib

import pytest


@pytest.mark.wave("setup")
def test_a(goes_down):
    os._exit(7)


def test_b():
    pathlib.Path("ran-b").touch()
