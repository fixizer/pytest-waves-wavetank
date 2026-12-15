"""A parent like the part script: two busy threads, then a state command started in a group of its own.
argv[1]: 'setpriv' or 'bare'; argv[2]: 'main' (started from the main thread, which waits) or 'thread' (started from a
thread that ends at once, leaving the command running); writes the command's pid to argv[3]."""
import os, subprocess, sys, threading, time
mode, where, pidfile = sys.argv[1], sys.argv[2], sys.argv[3]
stop = threading.Event()
for _ in range(2):
    threading.Thread(target=lambda: [time.sleep(0.01) for _ in iter(stop.is_set, True)], daemon=True).start()
command = (["setpriv", "--pdeathsig", "KILL", "--"] if mode == "setpriv" else []) + ["sleep", "300"]
def start():
    p = subprocess.Popen(command, process_group=0, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    open(pidfile, "w").write(str(p.pid))
    return p
if where == "main":
    p = start()
    p.wait()
else:
    t = threading.Thread(target=start)
    t.start(); t.join()   # the thread that forked the command ends here; the process lives on
    time.sleep(300)
