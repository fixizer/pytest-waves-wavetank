import fcntl, os, subprocess, sys, time
r, w = os.pipe()
os.set_blocking(w, False)
try:
    while True: os.write(w, b"x" * 4096)
except BlockingIOError: pass
os.set_blocking(w, True)
p = subprocess.Popen([sys.executable, "-B", "toy_fail_blocked2.py", sys.argv[1]], stdout=w, stderr=w)
try:
    print("exit code", p.wait(timeout=5))
except subprocess.TimeoutExpired:
    stack = open(f"/proc/{p.pid}/syscall").read().split()[0]
    print(f"HANG: 5 s after _fail started, the script has not exited (main thread in system call {stack}, 64 = write); "
          f"the record holds: {open('toy-fail-record2.txt').read().strip()[:90]}")
    p.kill(); p.wait()
