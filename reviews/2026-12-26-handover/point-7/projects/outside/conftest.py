"""A report of something that is no test: a check when a test starts (WHERE=before), when it has ended (WHERE=after), or
after the last test, where none runs (WHERE=end)."""
import os
import pytest

WHERE = os.environ.get("WHERE", "after")
DONE = []

def _report(config, nodeid="services::check"):
    report = pytest.TestReport(nodeid, ("services", 0, "check"), {}, "failed", "the service is down", "call", [], 0.0, 0.0, 0.0)
    config.hook.pytest_runtest_logreport(report=report)

def _worker(config):
    return hasattr(config, "workerinput")

@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):
    if not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.when} {report.outcome} {getattr(report, 'waves', 'no attribute')}\n")

@pytest.fixture(scope="session", autouse=True)
def cfg(pytestconfig):
    yield

def pytest_configure(config):
    global CONFIG
    CONFIG = config

def pytest_runtest_logfinish(nodeid):
    if WHERE == "after" and not DONE and not _worker(CONFIG):
        DONE.append(1)
        _report(CONFIG)

@pytest.hookimpl(wrapper=True)
def pytest_runtestloop(session):
    result = yield
    if WHERE == "end" and not _worker(CONFIG):
        _report(CONFIG)
    return result

def pytest_runtest_logstart(nodeid):
    if WHERE == "before" and not DONE and not _worker(CONFIG):
        DONE.append(1)
        _report(CONFIG)
