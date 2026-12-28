import pytest
from unittest import mock
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def config_file():
    with mock.patch("pathlib.Path.read_text", return_value="key = 1"):
        yield

def test_1(): pass
def test_2(): pass
def test_3(): pass
