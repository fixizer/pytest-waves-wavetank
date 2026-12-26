import pathlib
import pytest

@pytest.mark.wave("setup")
def test_a():
    assert not pathlib.Path("fail").exists()

def test_b():
    pathlib.Path("ran-test_b").touch()

def test_c():
    pathlib.Path("ran-test_c").touch()
