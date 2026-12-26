import pytest

@pytest.fixture(autouse=True)
def shown_name(request):
    """Shows the docstring of the test in its node id, for good."""
    node = request.node
    if node.function.__doc__:
        new = f"{node.nodeid} - {node.function.__doc__}" if " - " not in node.nodeid else node.nodeid
        if hasattr(node, "_id"):
            node._id = node._id.parse(new)
        else:
            node._nodeid = new

def pytest_runtest_logreport(report):
    if report.when == "call" and not hasattr(report, "node"):
        with open("waves.log", "a") as f:
            f.write(f"{report.nodeid} {report.outcome} {getattr(report, 'waves', None)}\n")
