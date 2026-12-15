"""The real _part of ea6c291 with fake_check.py in place of the check, REPO set to a throwaway clone (for the state
commands) and records in this directory.  argv: TESTS_DIR CLONE RECORD MODE (today | nonblocking)."""
import os, select, signal, sys
from pathlib import Path
tests, clone, record, mode = sys.argv[1:5]
sys.path.insert(0, tests)
import mutation_part as part
here = Path(__file__).resolve().parent
part.CHECK = here / "fake_check.py"
part.REPO = Path(clone)
if mode == "nonblocking":
    skipped = [0]
    def _say(text):
        """Write a line to the output only when the output takes it at once; else leave it out (the record has it)."""
        try:
            if not select.select([], [1], [], 0)[1]:
                skipped[0] += 1
                return
            part._write_all(1, (text + "\n").encode("utf-8", "replace"))
        except OSError:
            pass
    part._say = _say
descriptor = os.open(record, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC | os.O_TRUNC, 0o644)
writer = part._Writer(descriptor)
previous = {number: signal.SIG_DFL for number in part.SIGNALS}
sys.exit(part._part(writer, [str(here / f"printed-{mode}.txt")], [], here, previous))
