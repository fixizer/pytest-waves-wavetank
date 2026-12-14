#!/bin/bash
# gap.sh NAME STOP_AFTER STOP_FOR: a narrowed part whose runs are stretched by sleeping; the script alone is stopped
# with SIGSTOP STOP_AFTER seconds after the control line and continued STOP_FOR seconds later.
SP=$SP
P=$SP/r696/P; R=/root/pytest-waves-review-records/P
name=$1; after=$2; long=$3
cd $P
rm -f out/$name-flush.log
NARROW_LOG=$P/out/$name-flush.log setsid -w tools/part.sh $name --nice -10 --cores 4-7 -- > out/$name-stdout.txt 2>&1 &
sleep 1
pid=$(pgrep -f "mutation_part.py $R/$name.txt" | head -1)
echo "script pid $pid"
for i in $(seq 1 300); do grep -q "ok        control" $R/$name.txt 2>/dev/null && break; sleep 0.2; done
sleep $after
kill -STOP $pid; echo "$(date -u +%T.%N | cut -c1-12) SIGSTOP to $pid (the script alone)"
sleep $long
kill -CONT $pid; echo "$(date -u +%T.%N | cut -c1-12) SIGCONT"
wait
echo "ended"
