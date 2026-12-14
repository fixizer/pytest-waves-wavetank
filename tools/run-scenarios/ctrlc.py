"""Run pytest on the project p5b in a process group of its own and interrupt the whole group during the slow import.

usage: ctrlc.py PYTHON SRC OUT MARKERS [pytest args...]   (MARKERS: how many processes must have begun the slow import)
"""
import os, signal, subprocess, sys, time, shutil
from pathlib import Path

python, src, out, markers, *args = sys.argv[1:]
T = Path(__file__).resolve().parents[1]
mark = T / "tmp" / f"mark-{os.getpid()}"
shutil.rmtree(mark, ignore_errors=True)
mark.mkdir(parents=True)
env = {**os.environ, "PYTHONPATH": src, "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(T / "tmp" / "scratch"), "MARK_DIR": str(mark)}
with open(out, "wb") as log:
    process = subprocess.Popen([python, "-m", "pytest", "-p", "no:cacheprovider", *args], cwd=T / "proj" / "p5b",
                               env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    start = time.monotonic()
    while len(list(mark.iterdir())) < int(markers) and time.monotonic() - start < 20 and process.poll() is None:
        time.sleep(0.05)
    seen = len(list(mark.iterdir()))
    time.sleep(0.7)
    sent = time.monotonic() - start
    os.killpg(process.pid, signal.SIGINT)   # the whole process group, as Ctrl-C in a terminal
    try:
        code = process.wait(timeout=40)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        code = "NO END within 40 s"
    took = time.monotonic() - start
shutil.rmtree(mark, ignore_errors=True)
text = Path(out).read_text(errors="replace")
flags = [name for name in ("KeyboardInterrupt", "keyboard-interrupt", "INTERNALERROR", "Interrupted") if name in text]
errors = [line[:110] for line in text.splitlines() if line.startswith("ERROR: ")]
bangs = [line.strip("! ")[:80] for line in text.splitlines() if line.startswith("!!!")]
print(f"exit={code} markers={seen} interrupt at {sent:.1f}s, ended at {took:.1f}s flags={flags} bangs={bangs} errors={errors}")
