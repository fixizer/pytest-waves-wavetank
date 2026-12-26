import pathlib
import pytest

@pytest.mark.wave("setup")
async def test_a():
    assert 0

async def test_b():
    pathlib.Path("ran-test_b").touch()
