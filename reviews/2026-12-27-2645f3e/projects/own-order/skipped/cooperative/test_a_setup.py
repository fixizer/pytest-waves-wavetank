import pytest

pytestmark = pytest.mark.wave("setup")


@pytest.mark.asyncio_cooperative
async def test_s1():
    pass


@pytest.mark.skip(reason="not here")
@pytest.mark.asyncio_cooperative
async def test_s2():
    pass
