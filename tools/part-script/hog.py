import os, sys, time
end = time.time() + float(sys.argv[1])
n = 0
while time.time() < end:
    n += 1
t = os.times()
print(f"{sys.argv[2]}: pid {os.getpid()} sid {os.getsid(0)} nice {os.getpriority(os.PRIO_PROCESS, 0)} autogroup {open('/proc/self/autogroup').read().strip()} cpu {t.user + t.system:.2f} s of {sys.argv[1]} s, loops {n}")
