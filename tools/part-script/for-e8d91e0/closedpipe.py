"""closedpipe.py: refusals of tests/mutation_part.py of my clone whose output and error output are a pipe whose reader
has gone before the start; the exit code of each (2 wanted), and whether the record got anything."""
import fcntl, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, wait_for_no_mine_running

wait_for_no_mine_running()
repo = P / "repo"
def run(name, words, **kw):
    r, w = os.pipe(); os.close(r)
    record = R / f"w3-{name}.txt"
    size = record.stat().st_size if record.exists() else None
    p = subprocess.run([PY, "tests/mutation_part.py", *[str(record) if x == "RECORD" else x for x in words]], cwd=repo,
                       stdin=subprocess.DEVNULL, stdout=w, stderr=w, **kw)
    os.close(w)
    after = record.stat().st_size if record.exists() else None
    print(f"  {name}: exit code {p.returncode}; record {size} -> {after} bytes")

print("refusals into a closed pipe:")
run("usage", ["RECORD"])
run("control", ["RECORD", "--", "a\x1bb"])
run("below-tmp", ["/tmp/x-record.txt", "--"])
run("cores", ["RECORD", "--cores", "100", "--"])
(repo / "stray.txt").write_text("x")
run("not-clean", ["RECORD", "--nice", "-10", "--cores", "4-7", "--"])
(repo / "stray.txt").unlink()
# a record that another run is writing: hold a lock on it as a run does
record = R / "w3-locked.txt"
fd = os.open(record, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
run("locked", ["RECORD", "--state", "x"])
os.close(fd)
run("state-alone", ["RECORD", "--state", "with the output a closed pipe"])
