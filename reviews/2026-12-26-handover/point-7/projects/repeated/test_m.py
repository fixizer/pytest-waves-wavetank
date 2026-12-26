import os

import pytest


@pytest.mark.wave(os.environ["WAVE"])
def test_a():
    pass


def test_b():
    pass
