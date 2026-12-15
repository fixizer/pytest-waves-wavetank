import os, signal, subprocess, sys, time
PY = sys.executable
def alive(pid):
    try:
        st = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0]
        return st != "Z"
    except FileNotFoundError:
        return False
for mode in ("bare", "setpriv"):
    for where in ("main", "thread"):
        pidfile = f"pid-{mode}-{where}"
        if os.path.exists(pidfile): os.unlink(pidfile)
        parent = subprocess.Popen([PY, "-B", "pdeath_parent.py", mode, where, pidfile], start_new_session=True)
        while not os.path.exists(pidfile) or not open(pidfile).read():
            time.sleep(0.05)
        time.sleep(0.5)
        child = int(open(pidfile).read())
        before = alive(child)
        os.killpg(parent.pid, signal.SIGKILL)   # as the time limit does, to the group of the script
        parent.wait(); time.sleep(0.5)
        after = alive(child)
        print(f"{mode:8} started from {where:6}: command alive before the kill {before}, after SIGKILL to the parent's group {after}")
        if after:
            os.kill(child, signal.SIGKILL)
