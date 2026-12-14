#!/bin/bash
# limits.sh: run inside `unshare -m`.  A narrowed part whose runs are stretched by sleeping, watched by the unchanged
# script with another directory as its temporary directory (a small tmpfs of this mount namespace only) and with copies
# of /proc/meminfo and /proc/vmstat bound over the real ones in this mount namespace only.  One condition for each run.
SP=$SP
P=$SP/r288/P; R=/root/pytest-waves-review-records/r288; PY=$SP/x39/venv/bin/python
F=$P/faketmp; name=${1:-e-limits}
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mkdir -p $F/sub $P/fakeproc
mount -t tmpfs -o size=700m tmpfs $F/sub || exit 1
cp /proc/meminfo $P/fakeproc/meminfo; cp /proc/meminfo $P/fakeproc/meminfo.real; cp /proc/vmstat $P/fakeproc/vmstat
mount --bind $P/fakeproc/meminfo /proc/meminfo || exit 1
mount --bind $P/fakeproc/vmstat /proc/vmstat || exit 1
say() { echo "$(date -u +%T) $*"; }
lines() { grep -cE "^.{21}(ok|killed|SURVIVED) " $R/$name.txt 2>/dev/null || true; }
after_line() { while [ "$(lines)" -lt "$1" ]; do sleep 0.2; done; }
cd $P
NARROW_ENTRIES=6,7,8,9,10,11 NARROW_TESTS="tests/test_registration.py" NARROW_SLEEP="4,34" \
  $PY -B tools/fakemain.py $F/sub $R/$name.txt --nice -10 --cores 4-7 -- > out/$name-stdout.txt 2>&1 &
script=$!
after_line 1; sleep 5
touch $F/tox.ini; say "run 1: $F/tox.ini is there (the directory above the temporary one)"; sleep 20; rm $F/tox.ini; say "removed"
after_line 2; sleep 5
dd if=/dev/zero of=$F/sub/fill bs=1M count=260 status=none; say "run 2: $(df -m $F/sub | tail -1 | awk '{print $4}') MB free in the temporary directory"; sleep 20; rm $F/sub/fill; say "freed"
after_line 3; sleep 5
sed 's/^MemAvailable:.*/MemAvailable:    1048000 kB/' $P/fakeproc/meminfo.real > $P/fakeproc/meminfo; say "run 3: $(grep MemAvailable /proc/meminfo) (1023.4 MB)"; sleep 20; cat $P/fakeproc/meminfo.real > $P/fakeproc/meminfo; say "back to $(grep MemAvailable /proc/meminfo)"
after_line 4; sleep 5
sed 's/^oom_kill .*/oom_kill 1/' /proc/vmstat > $P/fakeproc/vmstat.new; cat $P/fakeproc/vmstat.new > $P/fakeproc/vmstat; say "run 4: $(grep '^oom_kill ' /proc/vmstat) in this mount namespace's /proc/vmstat"
after_line 5; say "run 5: nothing (the count of kills stays 1)"
after_line 6
before=$(grep -c " sample: " $R/$name.txt); while [ "$(grep -c ' sample: ' $R/$name.txt)" -eq "$before" ]; do sleep 0.1; done
touch $F/sub/pytest.ini; say "run 6: $F/sub/pytest.ini is there right after a sample"; sleep 8; rm $F/sub/pytest.ini; say "removed after 8 s"
wait $script; say "the script ended with $?"
