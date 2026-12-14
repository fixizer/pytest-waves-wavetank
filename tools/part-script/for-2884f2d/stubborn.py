"""stubborn.py NAME [KILL_AFTER]: a narrowed part; while a run of the tests lives, a process that ignores SIGTERM is started
OUTSIDE the tree of the script, in a session of its own, with the TMPDIR that the check gave the run (so it reads as a
process of that run).  Then SIGTERM to the script alone; with KILL_AFTER, SIGKILL to the script's group that many seconds
later, as a time limit does."""
import os, signal, subprocess, sys, time
from pathlib import Path
SP = Path("$SP")
P = SP / "r288/P"; R = Path("/root/pytest-waves-review-records/r288"); PY = str(SP / "x39/venv/bin/python")
name = sys.argv[1]; kill_after = float(sys.argv[2]) if len(sys.argv) > 2 else None
record = R / f"{name}.txt"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-stdout.txt", "w"), stderr=subprocess.STDOUT, start_new_session=True)
def run_tmpdir():
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                cmd = open(f"/proc/{d}/cmdline", "rb").read()
                if b"--no-waves" not in cmd: continue
                env = open(f"/proc/{d}/environ", "rb").read().split(b"\0")
            except OSError:
                continue
            tmp = next((v[7:].decode() for v in env if v.startswith(b"TMPDIR=")), "")
            if tmp and (Path(tmp).parent / "control").is_dir(): return tmp
while " ok        control" not in (record.read_text(errors="replace") if record.exists() else ""): time.sleep(0.1)
time.sleep(3)
tmp = run_tmpdir()
stubborn = subprocess.Popen([sys.executable, "-c", "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(120)"],
                            env={**os.environ, "TMPDIR": tmp}, start_new_session=True)
time.sleep(0.5)
say(f"a process that ignores SIGTERM, pid {stubborn.pid}, parent {os.getpid()} (not below the script {script.pid}), TMPDIR {tmp}")
os.kill(script.pid, signal.SIGTERM); sent = time.time(); say("SIGTERM to the script alone")
killed = False; ended = dead = None
while time.time() - sent < 6:
    if kill_after is not None and not killed and time.time() - sent >= kill_after:
        try: os.killpg(script.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        killed = True; say(f"SIGKILL to the group of the script, {kill_after} s after the SIGTERM")
    if ended is None and script.poll() is not None:
        ended = time.time() - sent; say(f"the script ended with {script.returncode}, {ended:.2f} s after the signal")
    if dead is None and stubborn.poll() is not None:
        dead = time.time() - sent; say(f"the process that ignores SIGTERM ended with {stubborn.returncode}, {dead:.2f} s after the signal")
    time.sleep(0.01)
lines = [l for l in record.read_text(errors="replace").splitlines()]
start = max(i for i, l in enumerate(lines) if " ok        control" in l)
for l in lines[start:]:
    if (l[:2] == "20" and " sample: " not in l) or l.startswith(("    directories", "    processes")) or l.strip()[:1].isdigit(): print("        " + l[:170])
if stubborn.poll() is None:
    say("the process that ignores SIGTERM is STILL ALIVE; killing it"); stubborn.kill(); stubborn.wait()
