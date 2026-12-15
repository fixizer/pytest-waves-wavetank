"""fsize.py NAME: a narrowed part (NARROW_SLEEP=20) whose record can grow by 10 bytes more once the control's "this run"
line is written (prlimit --fsize on the process of the script alone, so that the check and its runs keep theirs): the
next write, the sampler's, is cut.  Then the --state form with a limit that cuts its mark after 10 bytes, a --state
form with a limit that cuts it after the whole mark but before its end of line, and the --state form without a limit."""
import os, resource, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, table, below, kind

name = sys.argv[1]
record = R / f"{name}.txt"
record.unlink(missing_ok=True)
SCRIPT = str(P / "repo/tests/mutation_part.py")
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
before = check_dirs(); start = time.time()
script = subprocess.Popen([PY, SCRIPT, str(record), "--nice", "-10", "--cores", "4-7", "--"], cwd=P / "repo",
                          stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-stdout.txt", "w"),
                          stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "NARROW_SLEEP": "20"})
while " this run: " not in records_since(record, 0):
    time.sleep(0.02)
size = record.stat().st_size
subprocess.run(["prlimit", f"--pid={script.pid}", f"--fsize={size + 10}:{size + 10}"], check=True)
say(f"the control's 'this run' line is written; the record has {size} bytes; the script may write 10 more")
code = script.wait(timeout=120)
time.sleep(0.5)
say(f"the script ended with {code}; the record has {record.stat().st_size} bytes; it ends with {record.read_bytes()[-60:]!r}")
say(f"its output: {(P / 'out' / f'{name}-stdout.txt').read_text().splitlines()[-1][:200]!r}")
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
say(f"left: {mine_left([str(P / 'repo')], new) or 'none'}; my check directories {new}")
remove_dirs(new, say)

def limited(extra, label):
    size = record.stat().st_size
    limit = size + extra
    done = subprocess.run(["prlimit", f"--fsize={limit}:{limit}", PY, SCRIPT, str(record), "--state", label], cwd=P / "repo",
                          capture_output=True, text=True)
    say(f"--state with {extra} bytes of room: exit {done.returncode}; output {done.stdout.strip()[-120:]!r}; the record ends with {record.read_bytes()[-70:]!r}")
limited(10, "with 10 bytes of room")
limited(len(" <<the line was cut here>>"), "with room for the mark without its end of line")
done = subprocess.run([PY, SCRIPT, str(record), "--state", "with room"], cwd=P / "repo", capture_output=True, text=True)
say(f"--state without a limit: exit {done.returncode}")
for number, line in enumerate(record.read_text(errors="replace").splitlines(), 1):
    if "the line was cut here" in line or "a state alone" in line:
        print(f"    {number}: ...{line[-110:]}")
