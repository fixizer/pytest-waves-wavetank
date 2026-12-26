import pytest

pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


def test_1():
    pass


class TestK:
    def test_i(self):
        pass
