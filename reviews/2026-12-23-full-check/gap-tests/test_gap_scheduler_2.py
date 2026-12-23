"""Gap scheduler-2: the scheduler notes the stop of a group after an error in setup or teardown as well."""
import pytest


@pytest.mark.parametrize(
    "fixture, stopped_by",
    [
        pytest.param("raise RuntimeError('setup')", "error", id="setup"),
        pytest.param("yield\n    raise RuntimeError('teardown')", "passed, error", id="teardown"),
    ],
)
def test_worker_that_goes_down_after_an_error_stopped_its_group_gets_an_error(pytester, run, fixture, stopped_by):
    pytester.makeini("[pytest]\nwaves = a\n")
    # Ends the worker of test_stopped with an error, in the teardown of that test.
    pytester.makeconftest(
        """
        import os


        def pytest_runtest_teardown(item):
            if item.name == "test_stopped":
                os._exit(1)
        """
    )
    pytester.path.joinpath("test_1.py").write_text(
        f"""\
import pytest

pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]


@pytest.fixture
def resource():
    {fixture}


def test_error(resource):
    pass


def test_stopped():
    pass


def test_after():
    pass
"""
    )

    result = run("-n", "2")

    # The error of test_error, in its setup or in its teardown, stops its group.  The worker skips test_stopped and
    # goes down in its teardown.  test_stopped never ran, so it is no crash item and is not reported as failed: the
    # worker gets an error, as it does when the call of the first test failed.
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {"test_1.py::test_error": stopped_by, "test_1.py::test_stopped": "skipped"}
    assert result.skip_reasons == {"test_1.py::test_stopped": "group 'test_1.py' is stopped: test_1.py::test_error failed"}
    assert result.collection_errors == [result.worker_of("test_1.py::test_stopped")]
