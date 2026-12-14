"""Start pytest in its own process group, send SIGINT to the whole group after a delay, print the ending."""
import os, signal, subprocess, sys, time

python, cwd, delay, *args = sys.argv[1:]
proc = subprocess.Popen([python, "-m", "pytest", "-p", "no:cacheprovider", *args], cwd=cwd, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True, start_new_session=True,
                        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
time.sleep(float(delay))
os.killpg(proc.pid, signal.SIGINT)
try:
    out, _ = proc.communicate(timeout=40)
except subprocess.TimeoutExpired:
    os.killpg(proc.pid, signal.SIGKILL)
    out, _ = proc.communicate()
    print("TIMEOUT")
keep = [line[:90] for line in out.splitlines() if line.startswith("ERROR") or "KeyboardInterrupt" in line or "Interrupted" in line or " in " in line and line.startswith("=")]
print("exit", proc.returncode, "|", "; ".join(dict.fromkeys(keep)))
