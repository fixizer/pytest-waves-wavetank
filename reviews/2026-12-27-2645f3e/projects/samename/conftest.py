import pytest

LATER = []


def pytest_pycollect_makeitem(collector, name, obj):
    """The second test of the store runs after the test of the cache, as it needs a full cache."""
    if collector.nodeid == "test_m.py::TestStore::TestCases" and name == "test_2":
        LATER.append(pytest.Function.from_parent(collector, name=name))
        return []
    if collector.nodeid == "test_m.py::TestCache::TestCases" and name == "test_3":
        return [pytest.Function.from_parent(collector, name=name), *LATER]
    return None
