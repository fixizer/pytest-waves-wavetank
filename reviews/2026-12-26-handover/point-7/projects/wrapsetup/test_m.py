import pathlib
import pytest

@pytest.mark.wave("setup")
def test_a():
    """creates the database"""
    assert 0

def test_b():
    """drops all tables"""
    pathlib.Path("ran-test_b").touch()
