import pathlib, pytest
def test_app(): pathlib.Path("ran-test_app").touch()
@pytest.mark.wave("late")
def test_drop_the_database(): pathlib.Path("ran-test_drop_the_database").touch()
