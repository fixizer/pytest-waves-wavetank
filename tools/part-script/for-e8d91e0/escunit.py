"""escunit.py: _command of tests/mutation_part.py and _answer of tests/mutation_records.py (my clone) with LIMIT 3 s and a
git (bin-escape) that leaves a process of another session holding its pipes: does the call come back?"""
import importlib.util, os, signal, subprocess, sys, threading, time
from pathlib import Path
P = Path("$SP/re8/P")
flag = Path("/root/pytest-waves-review-records/re8/escape-now")
os.environ["PATH"] = f"{P / 'bin-escape'}:{os.environ['PATH']}"
sys.path.insert(0, str(P / "repo/tests"))
import mutation_part as mp
import mutation_records as mr
mp.LIMIT = 3
flag.touch()
def attempt(name, call):
    result = []
    t = time.monotonic()
    th = threading.Thread(target=lambda: result.append(call()), daemon=True); th.start(); th.join(20)
    print(f"  {name}: {'came back after %.1f s: %r' % (time.monotonic() - t, result[0]) if result else 'NOT BACK after 20 s (the limit is 3 s)'}", flush=True)
try:
    attempt("tests/mutation_part.py _command", lambda: mp._command(*mp.GIT, "rev-parse", "HEAD"))
    attempt("tests/mutation_records.py _answer", lambda: mr._answer("git", "rev-parse", "HEAD"))
finally:
    flag.unlink(missing_ok=True)
    for line in subprocess.run(["ps", "-eo", "pid,args"], capture_output=True, text=True).stdout.splitlines():
        if line.split(None, 1)[1:] and line.split(None, 1)[1].startswith("sleep 61"):
            os.kill(int(line.split()[0]), signal.SIGKILL); print(f"  killed {line.strip()}")
    os._exit(0)
