"""Two hooks that raise for a class.  HOW says what and when: error, fail or skip outside of the report that pytest makes, read when the
result of a report is read, or one with which pytest itself ends a run: exit, usage, stop, interrupt.  With AGAIN=1 the first hook raises
before pytest makes the report, and the session collects once more after a usage error, as with --looponfail of pytest-xdist."""
import os

import pytest

HOW, AGAIN = os.environ.get("HOW", "error"), "AGAIN" in os.environ


def rows(collector):
    yield from collector.collect()
    raise FileNotFoundError("rows.txt")


def stop():
    if HOW == "error":
        raise FileNotFoundError("rows.txt")
    if HOW == "fail":
        pytest.fail("no rows")
    if HOW == "skip":
        pytest.skip("no rows", allow_module_level=True)
    if HOW == "exit":
        pytest.exit("no rows", 7)
    if HOW == "usage":
        raise pytest.UsageError("no rows")
    if HOW == "stop":
        raise pytest.Session.Failed("no rows")
    if HOW == "interrupt":
        raise KeyboardInterrupt


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_make_collect_report(collector):
    if AGAIN and isinstance(collector, pytest.Class):
        stop()
    report = yield
    if not AGAIN and isinstance(collector, pytest.Class):
        stop()
    return report


@pytest.hookimpl(specname="pytest_make_collect_report")
def pytest_make_collect_report_read(collector):
    if HOW == "read" and isinstance(collector, pytest.Class):
        return pytest.CollectReport(collector.nodeid, "passed", None, rows(collector))


if AGAIN:

    @pytest.hookimpl(tryfirst=True)
    def pytest_collection(session):
        try:
            session.perform_collect()
        except pytest.UsageError:
            session.perform_collect()
        return True
