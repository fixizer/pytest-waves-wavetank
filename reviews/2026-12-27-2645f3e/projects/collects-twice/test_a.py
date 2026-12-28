import os

import pytest

pytestmark = pytest.mark.wave("setup")


def test_a1():
    assert not os.environ.get("BREAK")


def test_a2():
    pass
