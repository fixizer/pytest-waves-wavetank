"""inject.py NAME POINT [SIGNAL] [-- ARGUMENT ...]: run a narrowed part through the real main() of the unchanged
tests/mutation_part.py of my clone, in this process, and send SIGNAL (default TERM) to this process at one chosen
moment.  Only the moment of the signal is injected; everything else happens for real.

POINT   subreaper        when _part calls _subreaper(): the handlers are set, the check is not started
        popen            right after the check was started
        held:K           while the main thread writes the K-th verdict line into the record and holds the lock (trial c)
        verdict:K        right after the K-th verdict line was written, before its sample and its "this run" line
        pending:K        after the "this run" text of the K-th verdict line was held back, before the next line is taken
        wait             after the last line of the check, when _part calls check.wait(): the handlers are still set
        stateafter       while the state after a normal end is being written (the handlers are gone)
        second:SIG2      SIGNAL when the first sample after the control is taken; then SIG2 when the handler calls
                         _end_processes(): a second signal while the handler runs
The watchdog ends everything 60 s after the signal if the script has not ended, and exits with 3.
"""
import faulthandler, importlib.util, os, queue, signal, subprocess, sys, threading, time, types
from pathlib import Path

SP = Path("$SP")
P = SP / "r288/P"
R = Path("/root/pytest-waves-review-records/r288")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); sys.modules["mutation_part"] = mp; spec.loader.exec_module(mp)

argv = sys.argv[1:]
rest = []
if "--" in argv:
    rest = argv[argv.index("--") + 1:]; argv = argv[:argv.index("--")]
name, point = argv[0], argv[1]
sig = getattr(signal, "SIG" + (argv[2] if len(argv) > 2 else "TERM"))
record = R / f"{name}.txt"
kind, _, parameter = point.partition(":")
t0 = time.time()
sent = []

def say(text):
    os.write(1, f"[{time.time() - t0:6.2f}] {text}\n".encode())

def fire(what, number=None):
    sent.append(time.monotonic())
    number = sig if number is None else number
    say(f"INJECT: {what}: {signal.Signals(number).name} to this process now")
    os.kill(os.getpid(), number)

VERDICTS = tuple(f" {v:9} ".encode() for v in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN"))
state = {"verdicts": 0, "takes": 0, "outputs": 0, "gets": 0, "armed": False}

if kind == "subreaper":
    real_subreaper = mp._subreaper
    def _subreaper():
        real_subreaper()
        fire("_part has set its handlers and made itself the subreaper; the check is not started")
    mp._subreaper = _subreaper
elif kind in ("popen", "wait"):
    real_popen = subprocess.Popen
    class Popen(real_popen):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            if kind == "popen" and not sent and k.get("stdout") == subprocess.PIPE and "encoding" in k:
                fire("the check was started just now")
        def wait(self, *a, **k):
            if kind == "wait" and not sent and "mutation_check.py" in " ".join(map(str, self.args)):
                fire("the check has printed its last line; _part calls check.wait(), its handlers still set")
            return super().wait(*a, **k)
    mp.subprocess = types.SimpleNamespace(Popen=Popen, run=subprocess.run, PIPE=subprocess.PIPE, STDOUT=subprocess.STDOUT)
elif kind == "held":
    real_write_all = mp._write_all
    def _write_all(descriptor, data):
        real_write_all(descriptor, data)
        if not sent and descriptor != 1 and data[20:31] in VERDICTS:
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter):
                fire(f"the main thread has written verdict line {parameter} into the record and holds the lock")
    mp._write_all = _write_all
elif kind in ("verdict", "pending", "second"):
    real_take = mp._Samples.take
    def take(self):
        if threading.current_thread() is threading.main_thread():
            state["takes"] += 1  # 1 is the sample at the start; K + 1 is the one at verdict line K
            if kind == "verdict" and not sent and state["takes"] == int(parameter) + 1:
                fire(f"verdict line {parameter} is written; its sample and its 'this run' line are not")
            if kind == "pending" and state["takes"] == int(parameter) + 1:
                state["armed"] = True
        elif kind == "second" and not sent:
            fire("the sampler takes its first sample")
        return real_take(self)
    mp._Samples.take = take
    if kind == "pending":
        class Queue(queue.Queue):
            def get(self, *a, **k):
                if state["armed"] and not sent and k.get("timeout") == 1:
                    fire(f"the 'this run' text of verdict line {parameter} is held back; {self.qsize()} lines of the check wait in the queue")
                return super().get(*a, **k)
        mp.queue = types.SimpleNamespace(Queue=Queue, Empty=queue.Empty)
    if kind == "second":
        real_end = mp._end_processes
        def _end_processes():
            say(f"INJECT: the handler calls _end_processes(): {parameter} to this process now")
            os.kill(os.getpid(), getattr(signal, "SIG" + parameter))
            return real_end()
        mp._end_processes = _end_processes
elif kind == "stateafter":
    real_output = mp._output
    def _output(*command):
        state["outputs"] += 1
        if not sent and state["outputs"] == 5:  # four commands in the state before; the fifth opens the state after
            fire("the state after a normal end begins (git status)")
        return real_output(*command)
    mp._output = _output
else:
    raise SystemExit("unknown POINT")

def watchdog():
    deadline = time.monotonic() + 600
    while not sent and time.monotonic() < deadline:
        time.sleep(0.2)
    time.sleep(max(0.0, (sent[0] if sent else time.monotonic()) + 60 - time.monotonic()))
    try:
        say("WATCHDOG: the script has not ended 60 s after the signal. Stacks of its threads:")
        faulthandler.dump_traceback(all_threads=True)
        mp._end_processes()
    finally:
        os._exit(3)

threading.Thread(target=watchdog, daemon=True).start()
code = mp.main(["tests/mutation_part.py", str(record), "--nice", "-10", "--cores", "4-7", "--", *rest])
say(f"main() returned {code}")
sys.exit(code)
