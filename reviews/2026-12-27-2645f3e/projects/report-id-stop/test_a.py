import pytest

pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)


def test_a1():
    assert False


def test_a2():
    pass


def test_a3():
    pass
