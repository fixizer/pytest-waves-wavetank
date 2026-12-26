import pytest

@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Makes the report anew, as a plugin that changes it may."""
    report = yield
    return pytest.TestReport(report.nodeid, report.location, report.keywords, report.outcome, report.longrepr, report.when,
                             report.sections, report.duration, report.start, report.stop)

@pytest.hookimpl(trylast=True)
def pytest_runtest_logreport(report):
    if not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.when} {report.outcome} {getattr(report, 'waves', 'no attribute')}\n")
