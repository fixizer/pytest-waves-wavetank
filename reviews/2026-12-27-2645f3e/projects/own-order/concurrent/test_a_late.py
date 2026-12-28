import pytest

pytestmark = pytest.mark.wave("late")


def test_l1():
    pass


@pytest.mark.asyncio_concurrent(group="late")
async def test_l2():
    pass
