import pytest

pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)


def test_login():
    pass


def test_pages():
    assert False


def test_logout():
    pass
