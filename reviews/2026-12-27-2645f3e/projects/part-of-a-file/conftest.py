"""As the runner of buildkite-test-collector: it collects the files of each batch of tests and runs the tests of the batch alone."""
import pytest

BATCHES = [["test_a.py::test_a1", "test_b.py::test_b1"], ["test_c.py::test_c1"], ["test_a.py::test_a2", "test_b.py::test_b2"]]


@pytest.hookimpl(tryfirst=True)
def pytest_collection(session):
    return True


def pytest_runtestloop(session):
    known = {}
    for batch in BATCHES:
        paths = [name.split("::")[0] for name in batch if name not in known]
        if paths:
            known.update((item.nodeid, item) for item in session.perform_collect(paths))
        for name in batch:
            known[name].config.hook.pytest_runtest_protocol(item=known[name], nextitem=None)
    return True
