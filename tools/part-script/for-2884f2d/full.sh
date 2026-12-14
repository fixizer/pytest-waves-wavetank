#!/bin/bash
# full.sh: run inside `unshare -m`.  The record lies on a tmpfs of one page (4096 bytes) of this mount namespace only,
# so that it cannot be written any more in the middle of the part.
SP=$SP
P=$SP/r288/P; R=/root/pytest-waves-review-records/r288; PY=$SP/x39/venv/bin/python
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mkdir -p $R/tiny; mount -t tmpfs -o size=4k tmpfs $R/tiny || exit 1
cd $P/repo
t0=$(date +%s.%N); say() { echo "[$(echo "$(date +%s.%N) - $t0" | bc | cut -c1-6)] $*"; }
NARROW_ENTRIES=4,5 setsid $PY tests/mutation_part.py $R/tiny/rec.txt --nice -10 --cores 4-7 -- > $P/out/full-stdout.txt 2>&1 &
script=$!
last=""
for i in $(seq 1 600); do
  alive=$(kill -0 $script 2>/dev/null && echo "script running" || echo "script ended")
  now="$alive; of the check: $($PY - <<'PYEOF'
import os
from pathlib import Path
out = []
for d in os.listdir("/proc"):
    if d.isdigit():
        try:
            cmd = open(f"/proc/{d}/cmdline", "rb").read().decode(errors="replace").replace("\0", " ")
            env = open(f"/proc/{d}/environ", "rb").read().split(b"\0")
            st = open(f"/proc/{d}/stat", "rb").read().rsplit(b")", 1)[1].split()[0].decode()
        except OSError:
            continue
        tmp = next((v[7:].decode(errors="replace") for v in env if v.startswith(b"TMPDIR=")), "")
        if st != "Z" and ("repo/tests/mutation_check.py" in cmd and "-c" not in cmd.split()[:3] or (tmp and (Path(tmp).parent / "control").is_dir())):
            out.append("CHECK" if "mutation_check.py" in cmd else "RUN" if "-m pytest" in cmd else "WORKER")
print(" ".join(sorted(set(out))) or "nothing")
PYEOF
)"
  [ "$now" != "$last" ] && say "$now" && last="$now"
  case "$now" in "script ended; of the check: nothing") break;; esac
  sleep 0.3
done
wait $script; say "exit code of the script: $?"
say "size of the record: $(stat -c %s $R/tiny/rec.txt) bytes; its last lines:"; tail -3 $R/tiny/rec.txt | cut -c1-150
say "the end of the script's output:"; tail -4 $P/out/full-stdout.txt | cut -c1-170
cp $R/tiny/rec.txt $R/v1-record-full-copy.txt
umount $R/tiny; rmdir $R/tiny
ls -d /tmp/*/control 2>/dev/null
