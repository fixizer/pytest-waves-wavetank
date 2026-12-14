"""Reproduce the order "the signal arrives while the main thread writes a line" for the unchanged tests/mutation_part.py.

_part() runs for real (the narrowed check, the handler cut_off, the sampler).  The only injected fault is the moment of
the signal: the record's file object sends SIGTERM to this process while _Writer.write holds its lock in the main thread,
which is where a signal from outside is handled if it arrives during those lines."""
import faulthandler, importlib.util, os, signal, sys, tempfile, threading, time
from pathlib import Path

P = Path("$SP/r696/P")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
record = Path("/root/pytest-waves-review-records/P/deadlock.txt")
t0 = time.time()

class Out:
    def __init__(self, real):
        self.real, self.sent = real, False
    def write(self, text):
        count = self.real.write(text)
        if not self.sent and " ok        control" in text:
            self.sent = True
            print(f"[{time.time() - t0:5.1f}] the main thread is writing the control line under the lock: SIGTERM arrives now", flush=True)
            os.kill(os.getpid(), signal.SIGTERM)
        return count
    def flush(self):
        self.real.flush()

def watchdog():
    time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 40)
    try:
        print(f"[{time.time() - t0:5.1f}] WATCHDOG: the script has not ended. Stacks of its threads:", flush=True)
        faulthandler.dump_traceback(all_threads=True)
        sys.stderr.flush()
        print("the record since the command line (what reached the file):")
        lines = record.read_text().splitlines()
        start = max(i for i, l in enumerate(lines) if " command: " in l)
        for l in lines[start:]:
            print("    " + l[:150])
        alive = mp._processes()
        print(f"processes of a check or of its runs that are still alive ({len(alive)}):")
        for l in alive:
            print("    " + l[:40] + " ... " + l[-60:])
        sys.stdout.flush()
    finally:
        me = str(os.getpid())
        children = []
        for p in Path("/proc").iterdir():
            if p.name.isdigit():
                try:
                    if (p / "stat").read_text().rsplit(")", 1)[1].split()[1] == me:
                        children.append(int(p.name))
                except (OSError, IndexError):
                    pass
        for child in children:
            mp._end_processes(child)
        print(f"[{time.time() - t0:5.1f}] cleaned up {children}; leaving", flush=True)
        os._exit(3)

threading.Thread(target=watchdog, daemon=True).start()
os.environ.pop("TMPDIR", None)
with open(record, "a", encoding="utf-8") as out:
    writer = mp._Writer(Out(out))
    code = mp._part(writer, [], [], Path(tempfile.gettempdir()), None, None)
print("the script ended by itself with", code)
