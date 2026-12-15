"""A stand-in for the check (not named mutation_check.py, so no state takes it for one): prints the line of the control
and of two entries, each with a failing test, at set moments, and writes when it printed each to argv[1]."""
import sys, time
log = open(sys.argv[1], "w")
start = time.time()
def out(lines, at):
    time.sleep(max(0.0, start + at - time.time()))
    for line in lines:
        print(line)
    sys.stdout.flush()
    log.write(f"{time.strftime('%H:%M:%S', time.gmtime())} {lines[0][:30]}\n"); log.flush()
out(["ok        control (no change): 28 tests passed"], 2)
out(["killed    entry one: tests failed: 1", "            tests/x.py::a"], 6)
out(["killed    entry two: tests failed: 1", "            tests/x.py::b"], 10)
out(["2 killed, 0 SURVIVED, 0 STALE, 0 BROKEN"], 30)
