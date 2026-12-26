import pytest


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestK:
    example = True

    def test_1(self):
        pass

    def test_2(self):
        pass
