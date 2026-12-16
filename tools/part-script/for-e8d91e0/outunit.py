"""outunit.py: _say of tests/mutation_part.py at e8d91e0 (my clone) with several kinds of output, each in a child process
of its own (fd 1 is the output there, as in the script); a write that has not come back within 5 s is a wait."""
import fcntl, os, pty, select, signal, socket, subprocess, sys, termios, textwrap, time
from pathlib import Path

P = Path("$SP/re8/P")
PY = "$SP/x39/venv/bin/python"
CHILD = textwrap.dedent(f"""
    import importlib.util, os, stat, subprocess, sys, threading, time
    spec = importlib.util.spec_from_file_location("mutation_part", "{P}/repo/tests/mutation_part.py")
    mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
    lines, size = int(sys.argv[1]), int(sys.argv[2])
    longest = 0.0
    for i in range(lines):
        done = threading.Event()
        t = time.monotonic()
        threading.Thread(target=lambda: (mp._say("L%05d " % i + "x" * (size - 7)), done.set()), daemon=True).start()
        if not done.wait(5):
            os.write(2, b"CHILD: a write of line %d waited more than 5 s\\n" % i)
            os._exit(9)
        longest = max(longest, time.monotonic() - t)
    own = mp._OWN.get(1)
    fds = sorted(os.listdir("/proc/self/fd"))
    child_fds = subprocess.run(["ls", "/proc/self/fd"], capture_output=True, text=True, close_fds=False).stdout.split()
    os.write(2, ("CHILD: %d lines of %d bytes, the longest write %.2f ms; own descriptor %r; fd 1 blocking %r; "
                 "my fds %s; a child (close_fds=False) has %s\\n" % (lines, size, longest * 1000, own,
                 os.get_blocking(1), fds, child_fds)).encode())
    os._exit(0)
""")

def child(stdout, lines=200, size=150, **kw):
    t = time.monotonic()
    p = subprocess.Popen([PY, "-B", "-c", CHILD, str(lines), str(size)], stdout=stdout, stderr=subprocess.PIPE, **kw)
    if stdout not in (None, subprocess.DEVNULL) and isinstance(stdout, int):
        os.close(stdout)
    err = p.communicate(timeout=60)[1].decode(errors="replace").strip()
    return f"exit {p.returncode} in {time.monotonic() - t:.1f} s: {err}"

only = set(sys.argv[1:])
def case(name):
    return not only or name in only

if case("closedpipe"):
    r, w = os.pipe(); os.close(r)
    print("a pipe whose reader has gone:", child(w))
if case("readerexits"):
    r, w = os.pipe()
    reader = subprocess.Popen(["head", "-c", "1000"], stdin=r, stdout=subprocess.DEVNULL); os.close(r)
    print("a pipe whose reader exits after 1000 bytes:", child(w))
    reader.wait()
if case("socket"):
    a, b = socket.socketpair()
    a.setblocking(False)
    filled = 0
    try:
        while True:
            filled += a.send(b"#" * 4096)
    except BlockingIOError:
        pass
    a.setblocking(True)
    print(f"a Unix stream socket that nobody reads, filled ({filled} bytes):", child(os.dup(a.fileno())))
    b.close(); a.close()
if case("socketroom"):
    a, b = socket.socketpair()
    a.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
    print(f"a Unix stream socket with SO_SNDBUF {a.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)} that nobody reads:",
          child(os.dup(a.fileno()), lines=300, size=3000))
    b.close(); a.close()
if case("devnull"):
    print("/dev/null:", child(os.open("/dev/null", os.O_WRONLY)))
if case("devfull"):
    print("/dev/full:", child(os.open("/dev/full", os.O_WRONLY)))
if case("hungup"):
    master, slave = pty.openpty()
    os.close(master)  # the terminal is hung up: its other side is gone
    print("a terminal whose other side has closed:", child(slave))
if case("longline"):
    r, w = os.pipe()
    size = fcntl.fcntl(w, fcntl.F_GETPIPE_SZ)
    os.set_blocking(w, False)
    filled = 0
    try:
        while filled < size - 100:
            filled += os.write(w, b"x" * min(4096, size - 100 - filled))
    except BlockingIOError:
        pass
    os.set_blocking(w, True)
    print(f"a pipe with {size - filled} bytes of room, lines of 5000 bytes:", child(w, lines=3, size=5000))
    os.set_blocking(r, False)
    got = b""
    try:
        while True:
            chunk = os.read(r, 65536)
            if not chunk:
                break
            got += chunk
    except BlockingIOError:
        pass
    print(f"    what reached the pipe after the filling: {len(got) - filled} bytes: {got[filled:filled + 40]!r}...{got[-20:]!r}")
if case("ptyfull"):
    master, slave = pty.openpty()
    filler = os.open(os.ttyname(slave), os.O_WRONLY | os.O_NONBLOCK | os.O_NOCTTY)
    try:
        while True:
            os.write(filler, b"x" * 1024)
    except BlockingIOError:
        pass
    os.close(filler)
    print("a terminal that nobody reads, full:", child(slave, lines=50))
if case("ptyslow"):
    master, slave = pty.openpty()
    print("a terminal that nobody reads, lines of 150 bytes (2000):", child(slave, lines=2000))
