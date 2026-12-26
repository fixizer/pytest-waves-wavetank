def pytest_collection_finish(session):
    session.items[-1]._nodeid = session.items[-1]._id = session.items[-1].nodeid + "[x]"
