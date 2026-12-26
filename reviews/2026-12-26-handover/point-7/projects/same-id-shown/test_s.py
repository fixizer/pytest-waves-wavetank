"""A group that stops at its first failure."""
import pathlib

import pytest

pytestmark = [pytest.mark.wave("setup"), pytest.mark.wave_group(by="module", stop_on_failure=True)]


def test_first():
    assert 0


def test_second():
    pathlib.Path("ran-second").touch()
