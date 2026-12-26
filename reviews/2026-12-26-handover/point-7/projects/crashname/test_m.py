import os
import pytest

@pytest.mark.wave("setup")
def test_a():
    os._exit(7)

def test_b():
    pass
