import pytest


@pytest.hookimpl(trylast=True)
def pytest_runtest_teardown(item):
    """While test_b runs, a plugin makes a failed report of test_c, which has not run yet."""
    if item.name == "test_b":
        other = next(one for one in item.session.items if one.name == "test_c")
        call = pytest.CallInfo.from_call(lambda: 1 / 0, "call")
        report = pytest.TestReport.from_item_and_call(other, call)
        item.config.hook.pytest_runtest_logreport(report=report)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_logreport(report):
    """Sees report.waves before the hooks that are no wrappers."""
    if report.when == "call":
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.outcome} {getattr(report, 'waves', 'no attribute')}\n")
    return (yield)
