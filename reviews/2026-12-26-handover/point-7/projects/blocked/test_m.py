import pathlib
import time
import pytest

@pytest.mark.wave("setup")
def test_a():
    time.sleep(0.5)
    assert 0
