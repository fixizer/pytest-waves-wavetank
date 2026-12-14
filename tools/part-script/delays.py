"""delays.py FLUSHLOG WATCHLOG: for each line that the check handed to its output (time of the flush), when the line
appeared in the record (polled every 20 ms) and the stamp the script gave it; and the same for 'this run' and samples."""
import sys, re, time, calendar
flush = [(float(l.split(" ", 1)[0]), l.split(" ", 1)[1].rstrip("\n")) for l in open(sys.argv[1], encoding="utf-8")]
seen = []
for l in open(sys.argv[2], encoding="utf-8"):
    m = re.match(r"([0-9.]+) record line: (\S+Z) (.*)", l.rstrip("\n"))
    if m:
        seen.append((float(m[1]), calendar.timegm(time.strptime(m[2], "%Y-%m-%dT%H:%M:%SZ")), m[3]))
used = set()
worst = 0.0
for t, text in flush:
    hit = next((i for i, s in enumerate(seen) if i not in used and s[2] == text[:150 - 21] or (i not in used and s[2].rstrip() == text.rstrip()[:len(s[2].rstrip())] and text.strip())), None)
    if hit is None:
        print(f"{t:.3f}  NOT IN THE RECORD: {text[:80]!r}"); continue
    used.add(hit)
    appeared, stamp, _ = seen[hit]
    worst = max(worst, appeared - t)
    print(f"flushed {t:.3f}  in the record {appeared - t:+.3f} s later, stamp {stamp - int(t):+d} s against the second of the flush   {text[:70]}")
print(f"largest delay of a line of the check: {worst:.3f} s")
print("lines of the script itself:")
last_verdict = None
for i, (appeared, stamp, text) in enumerate(seen):
    if i in used:
        if re.match(r"(ok|FAILED|killed|SURVIVED|STALE|BROKEN) ", text): last_verdict = appeared
        if not text.startswith(" " * 12): pass
        last_check = appeared
        continue
    extra = ""
    if text.startswith("this run"):
        extra = f"  ({appeared - last_verdict:.3f} s after its verdict line, {appeared - last_check:.3f} s after the last line of the check)"
    print(f"  appeared {appeared:.3f} stamp {stamp} ({appeared - stamp:+.3f} s after its stamp)  {text[:60]}{extra}")
