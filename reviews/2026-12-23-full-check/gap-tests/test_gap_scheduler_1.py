"""Gap scheduler-1: the test list of every worker is compared with the first one, not only that of the second."""
import pytest


@pytest.mark.parametrize(
    "change",
    [
        pytest.param("if not third: del items[-1]", id="a test more"),
        pytest.param("if third: items.reverse()", id="another order"),
    ],
)
def test_third_worker_that_collects_different_tests_ends_the_run(pytester, run, change):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    # test_3 fails.  Were the lists of the first two workers alone compared, no worker would run it: the first list
    # lacks it, or the third worker, which is sent the last test of the first list, has another test in its place.
    pytester.makepyfile(
        test_a="""
            import pytest

            pytestmark = pytest.mark.wave_group(by="function")


            def test_1():
                pass


            def test_2():
                pass


            def test_3():
                assert False
        """
    )
    # The third worker collects differently, and it ends its collection only once the controller has the lists of
    # the other two, which are the same.  So its list is the third to arrive, whatever the timing.
    pytester.makeconftest(
        f"""
        import pathlib
        import time

        import pytest

        NOTES = pathlib.Path(__file__).parent


        @pytest.hookimpl(optionalhook=True)
        def pytest_xdist_node_collection_finished(node, ids):
            NOTES.joinpath("list-of-" + node.workerinput["workerid"]).touch()


        def pytest_collection_modifyitems(config, items):
            third = config.workerinput["workerid"] == "gw2"
            {change}
            deadline = time.monotonic() + 10
            while third and len(list(NOTES.glob("list-of-*"))) < 2:
                assert time.monotonic() < deadline, "the lists of the other workers have not arrived"
                time.sleep(0.01)
        """
    )

    result = run("-n", "3")

    # The run ends before any test runs, with one error that shows how the third list differs from the first.
    assert result.order == []
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert len(result.errors) == 1
    assert result.errors[0] in [f"ERROR: workers {first} and gw2 collected different tests:" for first in ("gw0", "gw1")]
    assert "+test_a.py::test_3" in result.stderr.lines
    assert "INTERNALERROR" not in result.stdout.str() + result.stderr.str()
