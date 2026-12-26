"""Docstring.

>>> 1 + 1
2
"""
import pytest

pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True, no_partial_selection=True)


def test_1():
    pass


def test_2():
    pass
