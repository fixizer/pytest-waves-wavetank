import os, signal, subprocess, sys, threading, time
tests, clone, mode = sys.argv[1:4]
record = f"toy-part-{mode}.txt"
r, w = os.pipe()
got = []; draining = threading.Event(); draining.set()
def drain():
    while True:
        if not draining.is_set():
            time.sleep(0.05); continue
        import select
        if not select.select([r], [], [], 0.1)[0]: continue
        if not draining.is_set(): continue
        data = os.read(r, 65536)
        if not data: return
        got.append(data)
threading.Thread(target=drain, daemon=True).start()
p = subprocess.Popen([sys.executable, "-B", "toy_part_alt.py", tests, clone, record, mode], stdout=w, stderr=w,
                     start_new_session=True)
while b"control (no change)" not in b"".join(got):
    time.sleep(0.05)
draining.clear(); time.sleep(0.2)
os.set_blocking(w, False)
try:
    while True: os.write(w, b"#" * 4096)
except BlockingIOError: pass
try:
    while True: os.write(w, b"#")
except BlockingIOError: pass
os.set_blocking(w, True)   # the description is shared with the script: its writes block again, as with a real pipe
print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] the control line reached the output; the output is now full")
time.sleep(10)
stuck = open(f"/proc/{p.pid}/task/{p.pid}/syscall").read().split()[0]
time.sleep(1)
print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] SIGTERM to the script alone")
os.kill(p.pid, signal.SIGTERM)
try:
    code = p.wait(timeout=20)
except subprocess.TimeoutExpired:
    code = "still running 20 s later"
    os.killpg(p.pid, signal.SIGKILL); p.wait()
print(f"exit: {code}"); print(f"the script's main thread was in system call {stuck} (64 = write) 1 s before the signal")
print("when fake_check.py printed:"); print("   " + open(f"printed-{mode}.txt").read().replace("\n", "\n   ").rstrip())
print("the record (samples left out, the state after cut to its first line):")
for line in open(record).read().splitlines():
    if " sample: " in line or line.startswith("    "): continue
    print("   " + line[:110])
