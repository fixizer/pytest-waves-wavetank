"""Could the handler read what is left in the check's output itself?  A reading thread waits in readline() on the
output of a child that prints one line and then nothing; a signal handler then reads from the same stream."""
import os, signal, subprocess, sys, threading, time
child = subprocess.Popen([sys.executable, "-c", "import time; print('line 1', flush=True); time.sleep(30)"],
                         stdout=subprocess.PIPE, encoding="utf-8", errors="replace")
got = []
threading.Thread(target=lambda: [got.append(line) for line in child.stdout], daemon=True).start()
time.sleep(0.5)
def handler(number, frame):
    t = time.monotonic()
    threading.Timer(3, lambda: (print(f"HANG: the handler waits in readline() for the stream that the reading thread "
                                       f"holds ({time.monotonic() - t:.1f} s)", flush=True), child.kill(), os._exit(1))).start()
    rest = child.stdout.readline()
    print(f"the handler read {rest!r}", flush=True); os._exit(0)
signal.signal(signal.SIGTERM, handler)
print(f"the reading thread has {got!r} and waits for more", flush=True)
os.kill(os.getpid(), signal.SIGTERM)
time.sleep(10)
