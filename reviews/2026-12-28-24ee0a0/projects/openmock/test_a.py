import pytest
from unittest import mock
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def config_file():
    with mock.patch("pathlib.Path.open", mock.mock_open(read_data="x")):
        yield

def test_1(): pass
def test_2(): pass
def test_3(): pass
