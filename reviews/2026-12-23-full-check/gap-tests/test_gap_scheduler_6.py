"""Gap scheduler-6: once a parked worker has gone down, a worker that waits for the next wave is sent nothing.

EndAParkedWorkerWhenWaveAEnds is a short form of EndTheParkedWorkerWhenWaveAEnds in tests/test_parallel.py.  In that
file, the test of that plugin needs only a second test in the module that the worker of test_last waits with.
"""
import os
import signal
import time

import pytest


class EndAParkedWorkerWhenWaveAEnds:
    """A plugin of the controller.  It ends a parked worker when the end of test_last, the last test of wave a, is handled.

    It waits until the shutdown flag of that worker is set, which the thread that receives the worker's events does.
    The controller handles the worker going down only after the end of the test, whatever the timing.
    """

    def __init__(self, directory):
        self._directory = directory
        self._tests = []
        #: The id of the worker that the plugin ended.
        self.ended = None

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, node, ids):
        self._tests = list(ids)

    @pytest.hookimpl(wrapper=True, optionalhook=True)
    def pytest_xdist_make_scheduler(self):
        scheduler = yield
        mark_test_complete = scheduler.mark_test_complete

        def end_a_parked_worker_first(node, item_index, duration=0):
            if self._tests[item_index] == "test_a.py::test_last":
                worker = next(worker for worker in scheduler.nodes if worker is not node)
                self.ended = worker.workerinput["workerid"]
                pid = int((self._directory / f"pid-{self.ended}").read_text())
                os.kill(pid, getattr(signal, "SIGKILL", signal.SIGTERM))
                deadline = time.monotonic() + 10
                while not worker.shutting_down:
                    assert time.monotonic() < deadline, "the worker has not gone down"
                    time.sleep(0.01)
            return mark_test_complete(node, item_index, duration)

        scheduler.mark_test_complete = end_a_parked_worker_first
        return scheduler


@pytest.mark.parametrize("workers", [2, 3])
def test_no_worker_that_waits_goes_on_once_another_parked_worker_has_gone_down(pytester, run, workers):
    pytester.makeini("[pytest]\nwaves = a b\n")
    pytester.makeconftest(
        """
        import os
        import pathlib

        import pytest


        def pytest_configure(config):
            workerinput = getattr(config, "workerinput", None)
            if workerinput is not None:
                pathlib.Path(__file__).with_name("pid-" + workerinput["workerid"]).write_text(str(os.getpid()))


        @pytest.fixture(autouse=True)
        def note(request):
            pathlib.Path(__file__).with_name("ran-" + request.node.name).touch()
        """
    )
    group_of_b = """
        import pytest

        pytestmark = pytest.mark.wave("b")


        def test_{0}():
            pass


        def test_{0}_next():
            pass
    """
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("a")
            def test_last():
                pass
        """,
        **{f"test_b{number}": group_of_b.format(f"b{number}") for number in range(1, workers + 1)},
    )
    plugin = EndAParkedWorkerWhenWaveAEnds(pytester.path)

    result = run("-n", str(workers), plugins=[plugin])

    # One worker has test_last and, as its next item, the first test of a group of wave b.  Every other worker waits
    # with the first test of such a group.  One of them goes down before the controller handles the end of test_last,
    # so the run is ending and wave b gets no verdict.  Each of the others waits with a test whose group has another
    # one.  Sent that one, it would run the test that it waits with, without a verdict, and report it as an error.
    # It is sent nothing: no test of wave b runs or is reported.
    assert result.outcomes == {"test_a.py::test_last": "passed"}
    assert [note.name for note in pytester.path.glob("ran-*")] == ["ran-test_last"]
    assert result.collection_errors == [plugin.ended]
    assert result.ret == pytest.ExitCode.TESTS_FAILED
    assert len(result.workers) == workers
