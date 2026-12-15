"""Can a signal handler take the lines out of the queue that the main thread reads?  The signal comes while the main
thread is inside the queue's get (forced: _get raises the signal itself, so the handler runs at the next bytecode,
with the queue's mutex held).  argv[1]: Queue (queue.Queue, pure Python, a threading.Lock) or SimpleQueue."""
import os, queue, signal, sys, threading, time
kind = sys.argv[1]
def watchdog():
    time.sleep(3)
    print(f"{kind}: HANG: the handler waited 3 s for the queue's lock, which the main thread holds", flush=True)
    os._exit(1)
threading.Thread(target=watchdog, daemon=True).start()
if kind == "Queue":
    class Q(queue.Queue):
        fired = False
        def _get(self):
            item = super()._get()
            if not Q.fired:
                Q.fired = True
                signal.raise_signal(signal.SIGTERM)   # the handler runs here, inside get, the mutex held
            return item
    q = Q()
else:
    q = queue.SimpleQueue()
for n in range(5):
    q.put(f"line {n}")
drained = []
def handler(number, frame):
    while True:
        try:
            drained.append(q.get_nowait())
        except queue.Empty:
            break
    print(f"{kind}: the handler took {len(drained)} lines out of the queue: no hang", flush=True)
    os._exit(0)
signal.signal(signal.SIGTERM, handler)
if kind == "SimpleQueue":
    # the closest interleaving for the C queue: the main thread blocks in get() on an empty queue, and the signal
    # comes from another thread while it waits; the handler runs inside get's wait
    while True:
        try: q.get_nowait()
        except queue.Empty: break
    for n in range(5): pass
    threading.Timer(0.3, lambda: (q.put("late line"), os.kill(os.getpid(), signal.SIGTERM))).start()
    q.get()
    time.sleep(1)
else:
    q.get()
