"""Log every catchable signal that this process gets, with the time; start one child in the same group that does the same."""
import os, signal, sys, time, subprocess
log = sys.argv[1]
role = sys.argv[2] if len(sys.argv) > 2 else "parent"
def note(text):
    with open(log, "a") as f:
        f.write(f"{time.time():.3f} {role} pid={os.getpid()} ppid={os.getppid()} pgid={os.getpgrp()} sid={os.getsid(0)} {text}\n")
fast = False
def handler(number, frame):
    global fast
    fast = True
    note(f"got signal {number} ({signal.Signals(number).name})")
for number in range(1, 32):
    if number in (signal.SIGKILL, signal.SIGSTOP, signal.SIGCHLD):
        continue
    try:
        signal.signal(number, handler)
    except (OSError, ValueError):
        pass
note(f"started; stdin={os.readlink('/proc/self/fd/0')} stdout={os.readlink('/proc/self/fd/1')} stderr={os.readlink('/proc/self/fd/2')} tty={os.isatty(0)}")
if role == "parent":
    subprocess.Popen([sys.executable, __file__, log, "child"])
end = time.time() + float(sys.argv[3]) if len(sys.argv) > 3 else time.time() + 300
while time.time() < end:
    time.sleep(0.1 if fast else 0.2)
    if fast or int(time.time() * 5) % 25 == 0:
        note("alive")
note("ended by itself")
