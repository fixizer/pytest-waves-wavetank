"""Gap scheduler-3: the stop of a group does not reach the group of the same name or key in another wave in a crash."""
import pytest


@pytest.mark.parametrize("group", ['"flow"', 'by="module"'], ids=["named group", "group by module"])
def test_worker_crash_in_a_group_of_the_same_key_as_one_stopped_in_another_wave_fails_the_test_it_was_running(
    pytester, run, group
):
    pytester.makeini("[pytest]\nwaves = a b\nwaves_continue_on_failure = a\n")
    pytester.makepyfile(
        test_m=f"""
            import os

            import pytest

            pytestmark = pytest.mark.wave_group({group}, stop_on_failure=True)


            @pytest.mark.wave("a")
            def test_a1():
                assert False


            @pytest.mark.wave("a")
            def test_a2():
                pass


            @pytest.mark.wave("b")
            def test_b1():
                pass


            @pytest.mark.wave("b")
            def test_b2():
                os._exit(1)


            @pytest.mark.wave("b")
            def test_b3():
                pass
        """
    )

    result = run("-n", "2")

    # The group of wave a stops at test_a1.  That of wave b has the same name or module, but it is a different group
    # and does not stop: test_b1 and test_b2 run.  So test_b2 is the crash item when it ends its worker, pytest-xdist
    # reports it as failed, and no error is reported for the worker.
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert result.outcomes == {
        "test_m.py::test_a1": "failed",
        "test_m.py::test_a2": "skipped",
        "test_m.py::test_b1": "passed",
        "test_m.py::test_b2": "failed",
    }
    assert result.collection_errors == []
    result.stdout.fnmatch_lines(["*worker 'gw*' crashed while running 'test_m.py::test_b2'*"])
