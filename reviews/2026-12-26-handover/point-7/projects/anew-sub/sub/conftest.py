import pytest

@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    report = yield
    return pytest.TestReport(report.nodeid, report.location, report.keywords, report.outcome, report.longrepr, report.when)

def pytest_runtest_logreport(report):
    with open("seen.txt", "a") as out:
        out.write(f"{report.when} {getattr(report, 'waves', 'NONE')}\n")
