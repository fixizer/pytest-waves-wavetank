"""Gap readme-7: a worker that goes down while it imports a test module gets an error, and the run fails.

test_gap_scheduler_5.py covers this change too, with two more moments at which a worker goes down.
"""
import pytest


@pytest.mark.parametrize(
    "other_worker, crashing_worker",
    [
        pytest.param('wait_for("down-gw1")', "pass", id="before the other worker has sent its tests"),
        # pytest-xdist has counted the tests of gw0 as collected by then, so without the error for gw1 the run, which
        # runs no test, would end with exit code 0.
        pytest.param("pass", 'wait_for("list-of-gw0")', id="after the other worker has sent its tests"),
    ],
)
def test_worker_that_goes_down_at_the_import_of_a_module_gets_an_error_and_no_test_runs(
    pytester, run, other_worker, crashing_worker
):
    pytester.makeini("[pytest]\nwaves = a b\nwaves_continue_on_failure = a\n")
    # The controller notes the test list of a worker and a worker's going down when it handles them, and a worker waits
    # for one of these notes.  So the order in which the controller handles the two is fixed, whatever the timing.
    pytester.makeconftest(
        """
        import pathlib

        import pytest

        NOTES = pathlib.Path(__file__).parent


        @pytest.hookimpl(optionalhook=True)
        def pytest_xdist_node_collection_finished(node, ids):
            NOTES.joinpath("list-of-" + node.workerinput["workerid"]).touch()


        @pytest.hookimpl(optionalhook=True)
        def pytest_testnodedown(node, error):
            NOTES.joinpath("down-" + node.workerinput["workerid"]).touch()
        """
    )
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("a")
            def test_a():
                pass
        """,
        test_b=f"""
            import os
            import pathlib
            import time

            import pytest


            def wait_for(note):
                deadline = time.monotonic() + 10
                while not pathlib.Path(__file__).with_name(note).exists():
                    assert time.monotonic() < deadline, f"no note {{note}}"
                    time.sleep(0.01)


            if os.environ.get("PYTEST_XDIST_WORKER") == "gw1":
                {crashing_worker}
                os._exit(1)
            {other_worker}


            @pytest.mark.wave("b")
            def test_b():
                pass
        """,
    )

    result = run("-n", "2")

    # No test was running on gw1, so pytest-xdist has none to report as failed.  pytest-waves reports an error for the
    # worker, and the run fails.  No test runs, since gw1 never sent its tests.
    assert result.collection_errors == ["gw1"]
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {}
    assert len(result.workers) == 2
