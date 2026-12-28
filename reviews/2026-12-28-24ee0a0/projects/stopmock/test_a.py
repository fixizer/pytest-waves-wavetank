import pytest
pytestmark = [pytest.mark.wave("setup"), pytest.mark.wave_group("g", stop_on_failure=True)]
def test_1(): assert False
def test_2(): pass
def test_3(): pass
