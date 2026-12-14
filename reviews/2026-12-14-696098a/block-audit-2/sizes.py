import re, os, sys
tot_b = tot_r = 0
for f in sys.argv[1:]:
    text = open(f, encoding="utf-8").read()
    size = len(text.encode())
    runs = len(re.findall(r"^\S+Z (?:ok|FAILED|killed|SURVIVED|STALE|BROKEN) {2,}", text, flags=re.M))
    samples = sum(1 for l in text.splitlines() if l[21:29] == "sample: ")
    sample_bytes = sum(len(l.encode()) + 1 for l in text.splitlines() if l[21:29] == "sample: ")
    state_bytes = states = 0
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"^\S+Z state ", lines[i]):
            states += 1
            state_bytes += len(lines[i].encode()) + 1
            i += 1
            while i < len(lines) and lines[i].startswith("    "):
                state_bytes += len(lines[i].encode()) + 1
                i += 1
        else:
            i += 1
    print(f"{os.path.basename(f):22} {size:6} bytes, {runs:2} runs, {states} states ({state_bytes} b), {samples:3} samples ({sample_bytes} b), {size / max(runs,1):6.0f} b a run, without the states {(size - state_bytes) / max(runs,1):6.0f}, a state {state_bytes / max(states,1):5.0f}")
    tot_b += size; tot_r += runs
print("together", tot_b, "bytes,", tot_r, "runs,", f"{tot_b / tot_r:.0f} bytes a run")
