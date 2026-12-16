"""fill.py NAME: a narrowed part in a session of its own; after the line of the control its own limit of the size of
a file (RLIMIT_FSIZE, prlimit) is set 300 bytes above the size of the record, so that the record fills during the part
(the check and its runs, started before, keep theirs).  Then the exit code, the record's end, what is left; then the
--state form on the same record marks the line that was cut."""
import os, resource, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, show_run, verdict_lines, wait_for_no_mine_running

name = sys.argv[1]
record = R / f"{name}.txt"
wait_for_no_mine_running()
record.unlink(missing_ok=True)
before = check_dirs(); start = time.time()
out = open(P / "out" / f"{name}-stdout.txt", "w")
p = subprocess.Popen([PY, "tests/mutation_part.py", str(record), "--nice", "-10", "--cores", "4-7", "--", "--part", "1/4"],
                     cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
while not any(" ok        control" in l for l in verdict_lines(records_since(record, 0))):
    if p.poll() is not None:
        raise SystemExit(f"ended before the control: {p.returncode}")
    time.sleep(0.1)
time.sleep(1)
size = record.stat().st_size
resource.prlimit(p.pid, resource.RLIMIT_FSIZE, (size + 300, resource.RLIM_INFINITY))
print(f"  the record has {size} bytes; the script's RLIMIT_FSIZE is now {size + 300}", flush=True)
code = p.wait()
print(f"  exit code {code} after {time.time() - start:.1f} s; record {record.stat().st_size} bytes", flush=True)
text = record.read_bytes()
print(f"  the record ends with a newline: {text.endswith(b'\n')}; its last 160 bytes: {text[-160:]!r}")
print("  the output's last lines: " + " / ".join((P / "out" / f"{name}-stdout.txt").read_text(errors="replace").splitlines()[-6:])[:900])
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"  left: processes {left or 'none'}; my check directories {new or 'none'}")
for pid, k in left:
    os.kill(pid, signal.SIGKILL)
remove_dirs(new)
done = subprocess.run([PY, "tests/mutation_part.py", str(record), "--state", "after the part was cut off"], cwd=P / "repo",
                      capture_output=True, text=True)
print(f"  the --state form on the same record: exit code {done.returncode}")
after = record.read_bytes()[len(text) - 200 :].decode(errors="replace").splitlines()
print("  around the cut: " + " / ".join(after[:4])[:700])
