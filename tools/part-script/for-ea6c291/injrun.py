"""injrun.py NAME POINT [SIGNAL] [--state LABEL | -- ARGUMENT ...]: inject.py in a session of its own; then the exit
code, this run's lines of the record, what is left, and the removal of my check's directory (one that appeared
after the start)."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since

name = sys.argv[1]
record = R / f"{name}.txt"
size_before = record.stat().st_size if record.exists() else 0
dirs_before = check_dirs()
start = time.time()
with open(P / "out" / f"{name}-stdout.txt", "w") as out:
    done = subprocess.run([PY, "-B", str(P / "tools/inject.py"), *sys.argv[1:]], cwd=P / "repo", stdout=out,
                          stderr=subprocess.STDOUT, start_new_session=True)
print(f"exit code {done.returncode} after {time.time() - start:.2f} s")
for line in (P / "out" / f"{name}-stdout.txt").read_text(errors="replace").splitlines():
    if any(word in line for word in ("INJECT", "WATCHDOG", "Traceback", "Error", "main() returned", "failed")):
        print("    out: " + line[:250])
print("-- this run's lines of the record (samples left out; states: their key lines):")
for line in records_since(record, size_before).splitlines():
    if " sample: " in line:
        continue
    if line.startswith("    ") and not line.startswith(("    commit", "    git status", "    hidden", "    python -m pip list", "    directories", "    processes", "    variables")):
        continue
    print("    " + line[:250])
time.sleep(0.3)
new = [d for d, c in check_dirs().items() if d not in dirs_before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"-- left: processes {left or 'none'}; my check directories {new or 'none'}")
for p, k in left:
    try:
        os.kill(p, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
