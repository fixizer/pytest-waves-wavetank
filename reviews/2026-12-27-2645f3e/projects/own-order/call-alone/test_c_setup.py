import os

import pytest

pytestmark = pytest.mark.wave("setup")


def test_s1():
    assert not os.environ.get("BREAK")


def test_s2():
    pass
