"""inject.py NAME POINT [SIGNAL] [--state LABEL | -- ARGUMENT ...]: run the real main() of the unchanged
tests/mutation_part.py of my clone (repo, e8d91e0 narrowed) in this process, and bring about one signal or one fault at
one chosen moment; everything else happens for real.

POINT   early            SIGNAL when end_cut_line() is called (lock held, no header, no handler of the script)
        header           SIGNAL right after the header is written (the early handler is set right after it)
        command:N        SIGNAL when _command() is called for the N-th time (state before: 1 rev-parse, 2 status,
                         3-4 the two ls-files of _hidden, 5 pip list, 6 df; state after a normal end: 7 to 12)
        cmdline          SIGNAL right after the command: line is written, before the cut-off handlers are set
        storm:K          SIGINT, SIGTERM and SIGHUP in a row right after the K-th verdict line is written
        exitline         SIGNAL right after the line "exit code: N" is written
        afterstate       SIGNAL right after the state after of a normal end is written (before the signals are blocked)
        inblock          SIGNAL while the signals are blocked and the handlers are given back
        afterlast        SIGNAL after the handlers are given back and the signals unblocked
        failbefore       an exception in the list of the processes of the state before
        failcmd          an exception when the record is written the command: line (not a RecordError)
        bothfail:K       at the K-th verdict line the sampling thread and the main thread both fail: the sampler's
                         failure is held between its taking of the run and its reading of `running`
        failexit         an exception (not a RecordError) when the line "exit code" is written
        killcheck:K      SIGKILL to the check right after the K-th verdict line (the check ends otherwise)
The watchdog ends everything 120 s after the moment if the script has not ended, and exits with 5."""
import faulthandler, importlib.util, os, queue, signal, subprocess, sys, threading, time, types
from pathlib import Path

SP = Path("$SP")
P = SP / "r32/P"
R = Path("/root/pytest-waves-review-records/r32")
CLONE = os.environ.get("CLONE", "repo")
spec = importlib.util.spec_from_file_location("mutation_part", P / CLONE / "tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); sys.modules["mutation_part"] = mp; spec.loader.exec_module(mp)
real_end_processes = mp._end_processes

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
    try:
        os.write(2, f"[{time.time() - t0:6.2f}] INJECT {text}\n".encode())
    except OSError:
        pass

def fire(what, number=None):
    sent.append(time.monotonic())
    number = sig if number is None else number
    say(f"{what}: {signal.Signals(number).name} to this process now")
    os.kill(os.getpid(), number)

def fault(what, error=RuntimeError):
    sent.append(time.monotonic())
    say(f"{what}: it fails now")
    raise error(f"brought about by inject.py: {what}")

def is_verdict(text):
    return text[:9].strip() in mp.VERDICTS and text[9:10] == " "

state = {"verdicts": 0, "commands": 0, "armed": False, "done": False}
real_write = mp._Writer.write

if kind == "early":
    real = mp._Writer.end_cut_line
    def end_cut_line(self):
        if not sent:
            fire("end_cut_line() is called: the lock is held, no header is written")
        return real(self)
    mp._Writer.end_cut_line = end_cut_line
elif kind in ("header", "cmdline", "storm", "exitline", "failcmd", "bothfail", "failexit", "killcheck"):
    def write(self, text, **options):
        if kind == "failcmd" and text.startswith("command: ") and not sent:
            fault("the write of the command: line", ValueError)
        if kind == "failexit" and text.startswith("exit code: ") and not sent:
            fault("the write of the line exit code", ValueError)
        if kind == "bothfail" and state.get("mainfail") and options.get("check") \
                and threading.current_thread() is threading.main_thread() and not state.get("mainfailed"):
            state["mainfailed"] = True
            say("the main thread fails at its next line of the check, while the sampler's fail is held")
            raise RuntimeError("brought about by inject.py: the main thread at a line of the check")
        line = real_write(self, text, **options)
        if kind == "header" and text.startswith(mp.HEADER) and not sent:
            fire("the header is written")
        if kind == "cmdline" and text.startswith("command: ") and not sent:
            fire("the command: line is written; the cut-off handlers are not set yet")
        if kind == "exitline" and text.startswith("exit code: ") and not sent:
            fire("the line exit code is written")
        if options.get("check") and is_verdict(text):
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter or 0):
                if kind == "storm" and not sent:
                    sent.append(time.monotonic())
                    def storm():
                        for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
                            say(f"storm after verdict line {parameter}: {signal.Signals(number).name}")
                            os.kill(os.getpid(), number)
                            time.sleep(0.15)
                    threading.Thread(target=storm, daemon=True).start()
                if kind == "killcheck" and not sent:
                    sent.append(time.monotonic())
                    for pid in os.listdir("/proc"):
                        if pid.isdigit():
                            try:
                                cmd = Path(f"/proc/{pid}/cmdline").read_bytes()
                            except OSError:
                                continue
                            if b"mutation_check.py" in cmd and int(pid) != os.getpid():
                                ppid = int(Path(f"/proc/{pid}/stat").read_bytes().rsplit(b")", 1)[1].split()[1])
                                if ppid == os.getpid():
                                    say(f"SIGKILL to the check {pid}")
                                    os.kill(int(pid), signal.SIGKILL)
                if kind == "bothfail" and not sent:
                    state["armed"] = True
        return line
    mp._Writer.write = write
    if kind == "bothfail":
        real_sample = mp._sample
        def sample(temporary):
            if state["armed"] and threading.current_thread() is not threading.main_thread() and not sent:
                sent.append(time.monotonic())
                say("the sampling thread fails now (a sample cannot be taken)")
                raise RuntimeError("brought about by inject.py: the sample of the sampling thread")
            return real_sample(temporary)
        mp._sample = sample
        real_take = mp._Ending._take
        def take(self):
            got = real_take(self)
            if got and threading.current_thread() is not threading.main_thread():
                state["mainfail"] = True
                say("the sampler's fail took the run; it is held 20 s before it reads `running`")
                time.sleep(20)
                say(f"the sampler's fail goes on: running is {self.running}")
            return got
        mp._Ending._take = take
elif kind == "command":
    real_command = mp._command
    def _command(*command, **kw):
        state["commands"] += 1
        if not sent and state["commands"] == int(parameter):
            fire(f"_command call {parameter}: {' '.join(command[:5])}")
        return real_command(*command, **kw)
    mp._command = _command
elif kind == "afterstate" or kind == "inblock" or kind == "afterlast":
    real_state = mp._Writer.state
    def state_(self, label_, *a, **k):
        result = real_state(self, label_, *a, **k)
        if label_ == "after" and kind == "afterstate" and not sent:
            fire("the state after a normal end is written")
        if label_ == "after":
            state["armed"] = True
        return result
    mp._Writer.state = state_
    real_mask = signal.pthread_sigmask
    def mask(how, signals):
        result = real_mask(how, signals)
        if state["armed"] and kind == "inblock" and how == signal.SIG_BLOCK and not sent:
            fire("the signals are blocked; the handlers are given back next")
        if state["armed"] and kind == "afterlast" and how == signal.SIG_UNBLOCK and not sent:
            fire("the signals are unblocked; the handlers are given back")
        return result
    mp.signal = types.SimpleNamespace(**{n: getattr(signal, n) for n in dir(signal) if not n.startswith("__")})
    mp.signal.pthread_sigmask = mask
elif kind == "failbefore":
    real_processes = mp._processes
    def processes():
        if not sent:
            fault("the list of the processes in the state before")
        return real_processes()
    mp._processes = processes
elif kind in ("afteralone", "afterrefusal"):
    # SIGNAL right after the last line of a state alone (the state's one write) or of a refused start is written
    def write(self, text, **options):
        line = real_write(self, text, **options)
        if not sent and ((kind == "afteralone" and text.startswith("state ") and label is not None)
                         or (kind == "afterrefusal" and text.startswith("start refused"))):
            fire(f"the last line of the run is written ({text[:40]!r})")
        return line
    mp._Writer.write = write
elif kind == "cutoffwrite":
    # SIGNAL 2 s after the K-th verdict line; the write of the line "cut off by signal N" fails (not a RecordError)
    def write(self, text, **options):
        if text.startswith("cut off by signal"):
            say("the write of the line of the cut-off fails now (ValueError)")
            raise ValueError("brought about by inject.py: the write of the line of the cut-off")
        line = real_write(self, text, **options)
        if options.get("check") and is_verdict(text):
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter or 1) and not sent:
                sent.append(time.monotonic())
                def later():
                    time.sleep(2)
                    say(f"2 s after verdict line {parameter or 1}: {signal.Signals(sig).name} to this process now")
                    os.kill(os.getpid(), sig)
                threading.Thread(target=later, daemon=True).start()
        return line
    mp._Writer.write = write
elif kind == "failfirstcmd":
    real_command = mp._command
    def _command(*command, **kw):
        if not sent:
            fault(f"the first command of the state ({' '.join(command[:4])})")
        return real_command(*command, **kw)
    mp._command = _command
elif kind == "failhalf":
    real_write_all = mp._write_all
    def write_all(descriptor, data):
        if not sent and b" state before\n" in data[:40]:
            sent.append(time.monotonic())
            half = data[: len(data) // 2]
            real_write_all(descriptor, half)
            say(f"the write of the state before stops after {len(half)} of {len(data)} bytes: ENOSPC")
            raise OSError(28, "No space left on device (brought about by inject.py)")
        return real_write_all(descriptor, data)
    mp._write_all = write_all
elif kind == "failafterrefusal":
    real_say = mp._say
    def say_(text, descriptor=1):
        if not sent and "start refused" in text:
            fault("the output of the line of the refusal")
        return real_say(text, descriptor)
    mp._say = say_
elif kind == "failalone":
    real_processes = mp._processes
    def processes():
        if not sent:
            fault("the list of the processes of the state alone")
        return real_processes()
    mp._processes = processes
elif kind == "failanyway":
    real_subreaper = mp._subreaper
    def subreaper():
        if not sent:
            fault("the subreaper, right before the command: line of a start with --start-anyway")
        return real_subreaper()
    mp._subreaper = subreaper
elif kind in ("bothfail2", "bothfailsig"):
    # bothfail2: at the K-th verdict line the main thread fails, and its fail is held 20 s once it has taken the run;
    # the sampling thread fails at its next sample meanwhile.  bothfailsig: as bothfail (the sampler first), and
    # SIGNAL 5 s into the 20 s hold.
    def write(self, text, **options):
        if (kind == "bothfail2" and options.get("check") and is_verdict(text) and not sent
                and threading.current_thread() is threading.main_thread()):
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter or 1):
                real_write(self, text, **options)
                state["armed"] = True
                fault("the main thread at its verdict line")
        if (kind == "bothfailsig" and state.get("mainfail") and options.get("check")
                and threading.current_thread() is threading.main_thread() and not state.get("mainfailed")):
            state["mainfailed"] = True
            say("the main thread fails at its next line of the check, while the sampler's fail is held")
            raise RuntimeError("brought about by inject.py: the main thread at a line of the check")
        line = real_write(self, text, **options)
        if kind == "bothfailsig" and options.get("check") and is_verdict(text):
            state["verdicts"] += 1
            if state["verdicts"] == int(parameter or 1) and not sent:
                state["armed"] = True
        return line
    mp._Writer.write = write
    real_sample = mp._sample
    def sample(temporary):
        if threading.current_thread() is not threading.main_thread():
            if kind == "bothfail2" and state.get("mainfail") and not state.get("samplerfailed"):
                state["samplerfailed"] = True
                say("the sampling thread fails now, while the main thread's fail is held")
                raise RuntimeError("brought about by inject.py: the sample of the sampling thread")
            if kind == "bothfailsig" and state["armed"] and not sent:
                sent.append(time.monotonic())
                say("the sampling thread fails now (a sample cannot be taken)")
                raise RuntimeError("brought about by inject.py: the sample of the sampling thread")
        return real_sample(temporary)
    mp._sample = sample
    real_take = mp._Ending._take
    def take(self):
        got = real_take(self)
        main = threading.current_thread() is threading.main_thread()
        if got and ((kind == "bothfail2" and main) or (kind == "bothfailsig" and not main)):
            state["mainfail"] = True
            say(f"the {'main' if main else 'sampling'} thread's fail took the run; it is held 20 s before it reads `running`")
            if kind == "bothfailsig":
                def later():
                    time.sleep(5)
                    say(f"5 s into the hold: {signal.Signals(sig).name} to this process now")
                    os.kill(os.getpid(), sig)
                threading.Thread(target=later, daemon=True).start()
            time.sleep(20)
            say(f"the fail goes on: running is {self.running}")
        return got
    mp._Ending._take = take
else:
    raise SystemExit("unknown POINT")

def watchdog():
    # As the threads of the script do not exist after the check, this one takes no signal: a signal to the process
    # goes to the main thread, as in the script after the end of the check.
    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT, signal.SIGHUP})
    deadline = time.monotonic() + 900
    while not sent and time.monotonic() < deadline:
        time.sleep(0.2)
    time.sleep(max(0.0, (sent[0] if sent else time.monotonic()) + 120 - time.monotonic()))
    try:
        say("WATCHDOG: the script has not ended 120 s after the moment. Stacks of its threads are in out/NAME.stacks")
        with open(P / "out" / f"{name}.stacks", "w") as f:
            faulthandler.dump_traceback(f, all_threads=True)
        real_end_processes()
    finally:
        os._exit(5)

threading.Thread(target=watchdog, daemon=True).start()
if label is not None:
    arguments = ["tests/mutation_part.py", str(record), "--state", label]
else:
    arguments = ["tests/mutation_part.py", str(record), "--nice", "-10", "--cores", "4-7",
                 *(["--start-anyway"] if os.environ.get("ANYWAY") == "1" else []), "--", *(rest or [])]
code = mp.main(arguments)
say(f"main() returned {code}")
sys.exit(code)
