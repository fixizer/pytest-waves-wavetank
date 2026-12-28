import pytest


def test_m1():
    pass


@pytest.mark.asyncio_concurrent(group="main")
async def test_m2():
    pass
