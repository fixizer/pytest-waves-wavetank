import pytest


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestTop:
    def test_a(self):
        pass

    def test_b(self):
        pass
