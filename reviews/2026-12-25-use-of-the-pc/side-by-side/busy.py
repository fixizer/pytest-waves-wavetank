"""busy.py SECONDS: how many of the processors were busy in each second (from /proc/stat), and the load."""
import sys, time
def read():
    v = [int(x) for x in open('/proc/stat').readline().split()[1:]]
    return sum(v), v[3] + v[4]
import os
n, out = os.cpu_count(), []
a = read()
for _ in range(int(sys.argv[1])):
    time.sleep(1); b = read()
    out.append(n * (1 - (b[1] - a[1]) / max(1, b[0] - a[0]))); a = b
print('busy of', n, ':', ' '.join(f'{x:.0f}' for x in out), '| mean %.1f' % (sum(out) / len(out)), '| load', open('/proc/loadavg').read().split()[0])
