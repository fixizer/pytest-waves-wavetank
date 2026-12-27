import pytest


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestShop:
    def test_buy(self):
        pass

    class TestCart:
        def test_add(self):
            pass
