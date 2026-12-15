"""The real _fail of ea6c291 with an output that nobody reads (a full pipe): does the script reach its exit 3?"""
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])          # tests/ of the review clone, read only (python -B)
import mutation_part as part
record = Path(__file__).resolve().parent / "toy-fail-record.txt"
descriptor = os.open(record, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC | os.O_TRUNC, 0o644)
writer = part._Writer(descriptor)
part._fail(writer, "the record cannot be written: [Errno 28] No space left on device (simulated)")
