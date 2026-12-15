"""inject.py NAME POINT [SIGNAL] [--state LABEL | -- ARGUMENT ...]: run the real main() of the unchanged
tests/mutation_part.py of my clone (repo) in this process, and send SIGNAL (default TERM) to this process at one chosen
moment.  Only the moment of the signal is injected; everything else happens for real.  Adapted to ea6c291.

POINT   early            when end_cut_line() is called: the lock is held, the early handler is set, no header written
        command:N        when _command() is called for the N-th time (state before: 1 rev-parse, 2 status, 3-5 the
                         three ls-files of _hidden, 6 pip list, 7 df; state after a normal end: 8 to 14)
        subreaper        when _part calls _subreaper(): the cut-off handlers are set, the check is not started
        popen            right after the check was started
        held:K           while the main thread writes the K-th verdict line into the record and holds the lock
        verdict:K        right after the K-th verdict line was written, before its sample and its "this run" line
        pending:K        after the "this run" text of the K-th verdict line was held back, before the next line is taken
        wait             after the last line of the check, when _part calls check.wait(): the handlers are still set
        endstate         when _end_processes() returns in the handler (the state after a cut-off begins next)
The watchdog ends everything 60 s after the signal if the script has not ended, and exits with 3.
"""
import faulthandler, importlib.util, os, queue, signal, subprocess, sys, threading, time, types
from pathlib import Path

SP = Path("$SP")
P = SP / "rea6/P"
R = Path("/root/pytest-waves-review-records/rea6")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); sys.modules["mutation_part"] = mp; spec.loader.exec_module(mp)

argv = sys.argv[1:]
rest = None; label = None
if "--" in argv:
    rest = argv[argv.index("--") + 1:]; argv = argv[:argv.index("--")]
if "--state" in argv:
    label = argv[argv.index("--state") + 1]; argv = argv[:argv.index("--state")]
name, point = argv[0], argv[1]
sig = getattr(signal, "SIG" + (argv[2] if len(argv) > 2 else "TERM"))
record = R / f"{name}.txt"
kind, _, parameter = point.partition(":")
t0 = time.time()
sent = []

def say(text):
    os.write(2, f"[{time.time() - t0:6.2f}] {text}\n".encode())

def fire(what, number=None):
    sent.append(time.monotonic())
    number = sig if number is None else number
    say(f"INJECT: {what}: {signal.Signals(number).name} to this process now")
    os.kill(os.getpid(), number)

VERDICT_AT = 23  # "2026-12-15T18:40:00Z | " is 23 characters
def is_verdict(data):
    text = data.decode(errors="replace")
    return text[20:23] == " | " and text[23:32].strip() in mp.VERDICTS and text[32:33] == " "

state = {"verdicts": 0, "takes": 0, "commands": 0, "armed": False}

if kind == "early":
    real = mp._Writer.end_cut_line
    def end_cut_line(self):
        fire("end_cut_line() is called: the lock is held, the early handler is set, no header is written")
        return real(self)
    mp._Writer.end_cut_line = end_cut_line
elif kind == "command":
    real_command = mp._command
    def _command(*command, **kw):
        state["commands"] += 1
        if not sent and state["commands"] == int(parameter):
            fire(f"_command call {parameter}: {' '.join(command[:4])}")
        return real_command(*command, **kw)
    mp._command = _command
elif kind == "subreaper":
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
        if not sent and descriptor != 1 and is_verdict(data):
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter):
                fire(f"the main thread has written verdict line {parameter} into the record and holds the lock")
    mp._write_all = _write_all
elif kind in ("verdict", "pending"):
    real_take = mp._Samples.take
    def take(self):
        if threading.current_thread() is threading.main_thread():
            state["takes"] += 1
            if kind == "verdict" and not sent and state["takes"] == int(parameter) + 1:
                fire(f"verdict line {parameter} is written; its sample and its 'this run' line are not")
            if kind == "pending" and state["takes"] == int(parameter) + 1:
                state["armed"] = True
        return real_take(self)
    mp._Samples.take = take
    if kind == "pending":
        class Queue(queue.Queue):
            def get(self, *a, **k):
                if state["armed"] and not sent and k.get("timeout") == 1:
                    fire(f"the 'this run' text of verdict line {parameter} is held back; {self.qsize()} lines wait")
                return super().get(*a, **k)
        mp.queue = types.SimpleNamespace(Queue=Queue, Empty=queue.Empty)
elif kind == "endstate":
    pass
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
if label is not None:
    arguments = ["tests/mutation_part.py", str(record), "--state", label]
else:
    arguments = ["tests/mutation_part.py", str(record), "--nice", "-10", "--cores", "4-7", "--", *(rest or [])]
code = mp.main(arguments)
say(f"main() returned {code}")
sys.exit(code)
