"""As toy_fail_blocked.py, with the select-gated _say of toy_part_alt.py."""
import os, select, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import mutation_part as part
def _say(text):
    try:
        if select.select([], [1], [], 0)[1]:
            part._write_all(1, (text + "\n").encode("utf-8", "replace"))
    except OSError:
        pass
part._say = _say
record = Path(__file__).resolve().parent / "toy-fail-record2.txt"
descriptor = os.open(record, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC | os.O_TRUNC, 0o644)
part._fail(part._Writer(descriptor), "the record cannot be written: [Errno 28] No space left on device (simulated)")
