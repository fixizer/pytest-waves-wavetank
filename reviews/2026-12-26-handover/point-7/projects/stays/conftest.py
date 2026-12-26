import pytest


def put(node, nodeid):
    if hasattr(node, "_id"):
        node._id = node._id.parse(nodeid)
    else:
        node._nodeid = nodeid


def pytest_runtest_setup(item):
    """Shows the docstring of the test in its node id, for good."""
    if item.function.__doc__ and " - " not in item.nodeid:
        put(item, f"{item.nodeid} - {item.function.__doc__}")


def pytest_runtest_logreport(report):
    if report.when == "call" and not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.outcome} {getattr(report, 'waves', None)}\n")
