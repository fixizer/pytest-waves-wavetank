import pytest
@pytest.fixture(scope="module")
def server():
    yield 1
    raise RuntimeError("the server does not stop")
def test_a(server): pass
@pytest.mark.wave("two")
def test_z(server): pass
