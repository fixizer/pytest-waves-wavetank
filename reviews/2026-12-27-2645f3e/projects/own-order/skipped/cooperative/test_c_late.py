import pytest

pytestmark = pytest.mark.wave("late")


@pytest.mark.asyncio_cooperative
async def test_l1():
    pass
