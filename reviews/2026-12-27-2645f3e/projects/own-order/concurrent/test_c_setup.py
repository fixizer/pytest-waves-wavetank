import os

import pytest

pytestmark = pytest.mark.wave("setup")


@pytest.mark.asyncio_concurrent(group="setup")
async def test_s1():
    assert not os.environ.get("BREAK")


def test_s2():
    pass
