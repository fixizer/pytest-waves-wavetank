import pytest

@pytest.mark.wave("setup")
def test_a():
    assert 0, "a known bug"

def test_b():
    pass
