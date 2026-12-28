import pytest
from unittest import mock


@pytest.fixture(scope="session", autouse=True)
def no_skip():
    with mock.patch("pytest.skip"):
        yield
