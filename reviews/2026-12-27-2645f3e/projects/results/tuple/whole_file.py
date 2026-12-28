import pytest


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(collector):
    from conftest import Csv, Line
    report = yield
    if isinstance(collector, Csv):
        report.result = report.result + (Line.from_parent(collector, name="whole"),)
    return report
