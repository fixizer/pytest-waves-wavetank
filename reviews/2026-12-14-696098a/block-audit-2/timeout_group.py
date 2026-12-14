import os, signal, sys, time
t0 = time.time()
name = sys.argv[1]
def got(number, _frame):
    print(f"{name} pid {os.getpid()} pgid {os.getpgid(0)}: signal {number} at {time.time() - t0:.2f} s", flush=True)
signal.signal(signal.SIGTERM, got)
if name == "parent":
    import subprocess
    child = subprocess.Popen([sys.executable, __file__, "child"])
while True:
    time.sleep(0.05)
    with open(f"alive-{name}.txt", "w") as f:
        f.write(f"{time.time() - t0:.2f}\n")
