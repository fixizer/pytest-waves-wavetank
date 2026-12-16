"""tlimit.py NAME SECONDS: a narrowed part under `timeout -k 1.5 -s TERM SECONDS`, its output a pipe that this tool
reads; while the check runs, the descriptors of the check and of its run are compared with the pipe of the output (no
descriptor of the script's own output may reach them).  Then the exit code, the record's last lines, what is left."""
import os, signal, subprocess, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, show_run, table, below, kind, wait_for_no_mine_running

name, seconds = sys.argv[1], sys.argv[2]
record = R / f"{name}.txt"
wait_for_no_mine_running()
size = record.stat().st_size if record.exists() else 0
r, w = os.pipe()
inode = os.fstat(w).st_ino
got = []
def reader():
    while True:
        data = os.read(r, 65536)
        if not data:
            return
        got.append(data)
threading.Thread(target=reader, daemon=True).start()
before = check_dirs(); start = time.time()
p = subprocess.Popen(["timeout", "-k", "1.5", "-s", "TERM", seconds, PY, "tests/mutation_part.py", str(record), "--nice",
                      "-10", "--cores", "4-7", "--"], cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=w, stderr=w,
                     start_new_session=True)
os.close(w)
seen = set()
while p.poll() is None:
    found = table()
    for pid in below(p.pid, found):
        if pid in found and kind(found[pid][2]) in ("CHECK", "RUN", "WORKER") and pid not in seen:
            try:
                links = [os.readlink(f"/proc/{pid}/fd/{fd}") for fd in os.listdir(f"/proc/{pid}/fd")]
            except OSError:
                continue
            seen.add(pid)
            hits = [link for link in links if link == f"pipe:[{inode}]"]
            print(f"  {kind(found[pid][2])} {pid}: {len(links)} descriptors, of the output pipe: {len(hits)} "
                  f"({', '.join(sorted(set(links)))[:160]})", flush=True)
    time.sleep(0.3)
print(f"exit code {p.returncode} after {time.time() - start:.2f} s")
show_run(records_since(record, size))
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"-- left: processes {left or 'none'}; my check directories {new or 'none'}")
for pid, k in left:
    try:
        os.kill(pid, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
