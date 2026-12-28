import pytest

pytestmark = pytest.mark.wave("setup")


@pytest.mark.xfail(run=False, reason="it hangs")
@pytest.mark.asyncio_concurrent(group="setup")
async def test_s1():
    pass


def test_s2():
    pass
