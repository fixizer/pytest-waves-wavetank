#!/bin/bash
# load.sh NAME: a narrowed part whose runs are stretched by sleeping (the part itself on cores 4-7); during the first
# entry 34 busy loops at niceness 19 run for 65 s on the slow cores 0-3 only; during the third entry 60 of them for 10 s.
SP=$SP
P=$SP/r696/P; R=/root/pytest-waves-review-records/P; PY=$SP/x39/venv/bin/python; name=$1
say() { echo "$(date -u +%T) $* (load $(cut -d' ' -f1 /proc/loadavg))"; }
lines() { grep -cE "^.{21}(ok|killed|SURVIVED) " $R/$name.txt 2>/dev/null || true; }
after_line() { while [ "$(lines)" -lt "$1" ]; do sleep 0.2; done; }
hogs() { for i in $(seq 1 $1); do nice -n 19 taskset -c 0-3 $PY $P/tools/hog.py $2 hog > /dev/null & done; }
cd $P
NARROW_ENTRIES=6,7,8 NARROW_TESTS="tests/test_registration.py" NARROW_SLEEP="10,95,50,45" \
  tools/part.sh $name --nice -10 --cores 4-7 -- > out/$name-stdout.txt 2>&1 &
script=$!
after_line 1; sleep 4; say "34 busy loops for 65 s on cores 0-3"; hogs 34 65
sleep 66; say "they have ended"
after_line 3
before=$(grep -c " sample: " $R/$name.txt); while [ "$(grep -c ' sample: ' $R/$name.txt)" -eq "$before" ]; do sleep 0.1; done
say "60 busy loops for 10 s on cores 0-3, right after a sample"; hogs 60 10; sleep 11; say "they have ended"
wait $script; say "the script ended with $?"
