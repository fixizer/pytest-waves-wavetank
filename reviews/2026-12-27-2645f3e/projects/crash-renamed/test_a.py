import os
import pytest
pytestmark = pytest.mark.wave('setup')
def test_a():
    os._exit(1)
