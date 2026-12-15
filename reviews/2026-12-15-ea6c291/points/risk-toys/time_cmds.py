import subprocess, sys, time, statistics
PY = sys.argv[1]
cmds = {
    "rev-parse": ["git", "rev-parse", "HEAD"],
    "status": ["git", "status", "--porcelain", "--untracked-files=all"],
    "ls-files -v": ["git", "ls-files", "-v", "-z"],
    "every (exclude-standard)": ["git", "ls-files", "-z", "--others", "--ignored", "--exclude-standard"],
    "old usual (per-directory)": ["git", "ls-files", "-z", "--others", "--ignored", "--exclude-per-directory=.gitignore"],
    "new root (exclude-from)": ["git", "ls-files", "-z", "--others", "--ignored", "--exclude-from=.gitignore"],
    "pip list": [PY, "-m", "pip", "list"],
    "df": ["df", "-h", "/tmp"],
}
for wrap in ([], ["/usr/bin/setpriv", "--pdeathsig", "KILL", "--"]):
    total = 0.0
    for name, c in cmds.items():
        times = []
        for _ in range(5):
            t = time.monotonic(); subprocess.run(wrap + c, capture_output=True, process_group=0); times.append(time.monotonic() - t)
        total += statistics.median(times)
        print(f"  {'setpriv ' if wrap else ''}{name:28} median {statistics.median(times)*1000:7.1f} ms  max {max(times)*1000:7.1f} ms")
    print(f"  total of medians {'with' if wrap else 'without'} setpriv: {total*1000:.0f} ms")
