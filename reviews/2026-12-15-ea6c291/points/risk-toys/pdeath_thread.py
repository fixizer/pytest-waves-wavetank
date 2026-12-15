"""Does the command die when the thread that started it ends (the man page's warning), with the process alive?"""
import os, subprocess, sys, threading, time
def alive(pid):
    try:
        return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False
holder = {}
def start():
    holder["p"] = subprocess.Popen(["setpriv", "--pdeathsig", "KILL", "--", "sleep", "30"], process_group=0)
    holder["tid"] = threading.get_native_id()
t = threading.Thread(target=start); t.start(); t.join()
time.sleep(1.0)
pid, tid = holder["p"].pid, holder["tid"]
tasks = os.listdir(f"/proc/{os.getpid()}/task")
ppid = [l for l in open(f"/proc/{pid}/status") if l.startswith("PPid")] if alive(pid) else ["gone"]
print(f"thread {tid} still a task of the process: {str(tid) in tasks}; command alive 1 s after the thread ended: {alive(pid)}; {ppid}")
holder["p"].kill(); holder["p"].wait()
