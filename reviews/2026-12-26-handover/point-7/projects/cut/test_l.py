import pathlib
import time
import pytest

@pytest.fixture
def server():
    pathlib.Path("ran-server-up").touch()
    yield
    pathlib.Path("ran-server-down").touch()

def test_long(server):
    time.sleep(14)
    pathlib.Path("ran-long-finished").touch()
