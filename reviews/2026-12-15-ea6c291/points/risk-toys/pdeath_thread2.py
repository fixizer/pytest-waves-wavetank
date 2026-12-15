"""As pdeath_thread.py, but the thread lives 0.5 s after the start, so that setpriv has set the signal before it ends."""
import os, subprocess, sys, threading, time
def alive(pid):
    try:
        return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False
holder = {}
def start():
    holder["p"] = subprocess.Popen(["setpriv", "--pdeathsig", "KILL", "--", "sleep", "30"], process_group=0)
    time.sleep(0.5)
t = threading.Thread(target=start); t.start(); t.join()
time.sleep(1.0)
p = holder["p"]
print(f"command alive 1 s after the thread that started it ended (it lived 0.5 s): {alive(p.pid)}; returncode {p.poll()}")
if p.poll() is None: p.kill()
p.wait()
