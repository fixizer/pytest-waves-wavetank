import time
import pytest
pytestmark = pytest.mark.wave("setup")
def test_a():
    time.sleep(0.5)
    assert False
