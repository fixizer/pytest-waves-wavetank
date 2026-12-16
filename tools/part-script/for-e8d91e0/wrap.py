"""wrap.py -- COMMAND ...: wait for no mine.running, run COMMAND, then report what is left of my clone and my check
directories, and remove those directories (made after the start)."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, check_dirs, mine_left, remove_dirs, wait_for_no_mine_running
wait_for_no_mine_running()
before = check_dirs(); start = time.time()
code = subprocess.run(sys.argv[sys.argv.index("--") + 1:]).returncode
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"-- wrap: exit code {code}; left: processes {left or 'none'}; my check directories {new or 'none'}", flush=True)
for p, k in left:
    try:
        os.kill(p, signal.SIGKILL)
    except OSError:
        pass
remove_dirs(new)
