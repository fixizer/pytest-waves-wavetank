"""subprocess.run(timeout=) on a command that started a child of its own, in a group of its own (process_group=0):
does run() come back at the limit, and is the child of the command left?"""
import os, signal, subprocess, time
def alive(pid):
    try:
        return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False
t = time.monotonic()
try:
    subprocess.run(["sh", "-c", "sleep 107 & echo $! > grandchild.pid; sleep 108"], capture_output=True, timeout=1,
                   process_group=0)
except subprocess.TimeoutExpired as error:
    print(f"run() raised TimeoutExpired (no OSError) after {time.monotonic() - t:.2f} s: {type(error).__mro__[1].__name__}")
time.sleep(0.3)
g = int(open("grandchild.pid").read())
print(f"the command's own child (sleep 107) alive after run() killed the command: {alive(g)}")
if alive(g):
    os.killpg(os.getpgid(g), signal.SIGKILL); time.sleep(0.2)
    print(f"after killpg of the command's group: alive {alive(g)}")
os.unlink("grandchild.pid")
