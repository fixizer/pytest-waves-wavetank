import pytest
pytestmark = [pytest.mark.wave("main"), pytest.mark.wave_group(by="module", no_partial_selection=True)]
def test_1(): pass
def test_2(): pass
def test_3(): pass
