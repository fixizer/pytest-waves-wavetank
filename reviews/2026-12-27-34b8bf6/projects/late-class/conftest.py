import pytest

LATE = []


@pytest.hookimpl(wrapper=True)
def pytest_pycollect_makeitem(collector, name, obj):
    """The classes run at the end of the run."""
    made = yield
    if isinstance(made, pytest.Class):
        LATE.append(made)
        return []
    return made


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(session, items):
    for one in LATE:
        items.extend(session.genitems(one))
