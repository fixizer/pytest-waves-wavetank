"""With the real _Samples and _Writer of ea6c291: a handler that takes a sample (as one that writes the lines read
'with the sample at each line' would) while the main thread is inside samples.take(), as it is at every line of an
entry.  The signal is raised inside _sample, so the handler runs with _Samples._lock held.  Run with python -B."""
import os, signal, sys, threading, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])          # the tests/ directory of the review clone, read only (python -B)
import mutation_part as part
here = Path(__file__).resolve().parent
record = here / "toy-record.txt"
descriptor = os.open(record, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC | os.O_TRUNC, 0o644)
writer = part._Writer(descriptor)
samples = part._Samples(writer, here)
real = part._sample
raised = []
def sample(temporary):
    found = real(temporary)
    if not raised:
        raised.append(1)
        signal.raise_signal(signal.SIGTERM)   # the handler runs here: the main thread holds _Samples._lock
    return found
part._sample = sample
def handler(number, frame):
    writer.write("| killed    a line read before the signal: tests failed: 1", check=True)
    samples.take()                           # the sample at that line
    writer.write("cut off by signal 15")
    print("the handler wrote the line, its sample and 'cut off': no hang", flush=True)
    os._exit(0)
signal.signal(signal.SIGTERM, handler)
def watchdog():
    time.sleep(3)
    print("HANG: the handler waits for _Samples._lock, which the interrupted main thread holds", flush=True)
    os._exit(1)
threading.Thread(target=watchdog, daemon=True).start()
writer.write("| killed    the line of an entry: tests failed: 2", check=True)
samples.take()                               # the main thread takes the sample at that line
