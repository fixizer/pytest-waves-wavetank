"""When select says that the write end of a pipe can be written, does a write of one line return at once?"""
import fcntl, os, select, threading, time
def writable(fd):
    return bool(select.select([], [fd], [], 0)[1])
def timed_write(fd, data):
    done = []
    t = threading.Thread(target=lambda: done.append(os.write(fd, data)), daemon=True)
    t.start(); t.join(0.5)
    return f"wrote {done[0]} bytes" if done else "BLOCKED"
print("page size", os.sysconf("SC_PAGE_SIZE"))
for room in (0, 1, 100, 424, 5000):
    r, w = os.pipe()
    size = fcntl.fcntl(w, 1032)
    os.set_blocking(w, False)
    filled = 0
    try:
        while filled < size - room:
            filled += os.write(w, b"x" * min(4096, size - room - filled))
    except BlockingIOError:
        pass
    os.set_blocking(w, True)
    line = b"2026-12-15T10:16:46Z | killed    an entry: tests failed: 2\n"   # about 60 bytes
    sel = writable(w)
    print(f"pipe {size} B, filled {filled} B (room asked {room}): select says writable={sel}; a line written anyway: "
          f"{timed_write(w, line) if sel else 'not tried (it would be left out of the output)'}")
    if not sel:
        print(f"    blocking write without select: {timed_write(w, line)}")
    os.close(r)
