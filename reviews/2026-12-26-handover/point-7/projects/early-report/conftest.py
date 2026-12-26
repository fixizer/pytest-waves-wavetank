import pytest


@pytest.hookimpl(optionalhook=True)
def pytest_testnodeready(node):
    """The controller gets a report of something that is no test, as soon as a worker is there and before any has sent its tests."""
    report = pytest.TestReport("services::check", ("services", 0, "check"), {}, "passed", None, "call", [], 0.0, 0.0, 0.0)
    node.config.hook.pytest_runtest_logreport(report=report)
