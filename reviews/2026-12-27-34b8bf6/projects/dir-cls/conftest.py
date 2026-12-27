import pytest


@pytest.hookimpl(wrapper=True)
def pytest_pycollect_makeitem(collector, name, obj):
    made = yield
    if name == "TestTop":
        return [made, pytest.Dir.from_parent(made, path=collector.path.parent / "extra")]
    return made
