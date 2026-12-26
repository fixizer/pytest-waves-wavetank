import pytest
def put(node, nodeid):
    if hasattr(node, "_id"): node._id = node._id.parse(nodeid)
    else: node._nodeid = nodeid
@pytest.fixture
def renamed(request):
    node = request.node
    class Rename:
        def __init__(self, name): self.name = name
        def __enter__(self): self.old = node.nodeid; put(node, f"{self.old}[{self.name}]")
        def __exit__(self, *a): put(node, self.old)
    return Rename
