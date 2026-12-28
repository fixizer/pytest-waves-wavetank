import pytest

pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


def test_quick():
    pass


class TestRows:
    def test_row(self):
        pass
