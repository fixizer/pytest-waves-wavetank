"""blocked.py NAME ROOM (adapted to e8d91e0): a narrowed part whose standard output is a pipe that nobody reads and that has ROOM bytes left,
so that the script blocks in a write to its output; then SIGTERM to the script alone, and what happens for 12 s."""
import fcntl, os, signal, subprocess, sys, time
from pathlib import Path
SP = Path("$SP")
P = SP / "re8/P"; R = Path("/root/pytest-waves-review-records/re8"); PY = str(SP / "x39/venv/bin/python")
name, room = sys.argv[1], int(sys.argv[2])
record = R / f"{name}.txt"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
r, w = os.pipe()
size = fcntl.fcntl(w, 1032)  # F_GETPIPE_SZ
os.set_blocking(w, False)
filled = 0
try:
    while True:
        filled += os.write(w, b"x" * min(4096, size - room - filled) or b"")
        if filled >= size - room: break
except BlockingIOError:
    pass
os.set_blocking(w, True)
say(f"a pipe of {size} bytes holds {filled}: {size - filled} bytes of room for the script's output, and nobody reads it")
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          stdin=subprocess.DEVNULL, stdout=w, stderr=w, start_new_session=True, cwd=P / "repo")
def part():
    out = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                fields = open(f"/proc/{d}/stat", "rb").read().rsplit(b")", 1)[1].split()
                cmd = open(f"/proc/{d}/cmdline", "rb").read().decode(errors="replace").replace("\0", " ")
            except OSError:
                continue
            out[int(d)] = (int(fields[1]), fields[0].decode(), cmd)
    below, grew = {script.pid}, True
    while grew:
        more = {c for c, v in out.items() if v[0] in below} - below
        below |= more; grew = bool(more)
    kinds = {}
    for p in below - {script.pid}:
        k = ("CHECK" if "mutation_check.py" in out[p][2] else "RUN" if "-m pytest" in out[p][2] else "WORKER" if "stdin.readline" in out[p][2] else "other") + (" zombie" if out[p][1] == "Z" else "")
        kinds[k] = kinds.get(k, 0) + 1
    return kinds
def lines():
    return [l for l in (record.read_text(errors="replace").splitlines() if record.exists() else []) if l[:2] == "20"]
while not any(" ok        control" in l for l in lines()) and script.poll() is None:
    time.sleep(0.2)
time.sleep(20)
say(f"20 s after the control line: script {'running' if script.poll() is None else 'ended ' + str(script.poll())}; below it: {part()}")
say("the last lines of the record: ")
for l in lines()[-3:]: print("        " + l[:150])
state = Path(f"/proc/{script.pid}/task/{script.pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
say(f"the main thread of the script is in state {state}; wchan/syscall: {Path(f'/proc/{script.pid}/task/{script.pid}/syscall').read_text().split()[0]} (64 = write on aarch64)")
os.kill(script.pid, signal.SIGTERM); say("SIGTERM to the script alone")
last = None; end = time.time() + 12
while time.time() < end:
    text = f"script {'running' if script.poll() is None else 'ended ' + str(script.poll())}; below it: {part()}"
    if text != last: say(text); last = text
    time.sleep(0.2)
say("the last lines of the record: ")
for l in lines()[-3:]: print("        " + l[:150])
say(f"the script's output that reached the pipe after the filling: {os.read(r, size)[filled:][-400:]!r}"[:700])
try:
    os.killpg(script.pid, signal.SIGKILL)
except ProcessLookupError:
    pass
script.wait(); say(f"the group is killed; the script: {script.returncode}")
