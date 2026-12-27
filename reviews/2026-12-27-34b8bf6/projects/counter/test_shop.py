import pytest




def test_1():
    pass


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestShop:
    def test_2(self):
        pass

    def test_3(self):
        pass
