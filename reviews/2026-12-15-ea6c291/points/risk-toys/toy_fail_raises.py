"""The real _Writer and _fail of ea6c291: _fail runs in the sampling thread and something inside it raises (here
_end_processes, as /proc that cannot be listed would make it).  What happens to the main thread's later writes?"""
import os, sys, threading
from pathlib import Path
sys.path.insert(0, sys.argv[1])          # tests/ of the review clone, read only (python -B)
import mutation_part as part
record = Path(__file__).resolve().parent / "toy-fail-raises.txt"
descriptor = os.open(record, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC | os.O_TRUNC, 0o644)
writer = part._Writer(descriptor)
def broken():
    raise OSError(24, "Too many open files (simulated in _end_processes)")
part._end_processes = broken
def sampler():
    part._fail(writer, "a sample cannot be taken: OSError(24, 'Too many open files')")
t = threading.Thread(target=sampler, daemon=True)
t.start(); t.join()
writer.write("| killed    a later entry: tests failed: 3", check=True)
writer.write("exit code: 0", show=True)
print(f"the main thread went on after the failed _fail; the record holds {len(record.read_text().splitlines())} lines:"
      f" {record.read_text()!r}")
sys.exit(0)
