import pytest
from unittest import mock
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def config_path():
    with mock.patch("os.path.join", return_value="/data/config.ini"):
        yield

def test_1(): pass
def test_2(): assert False, "this test fails"
