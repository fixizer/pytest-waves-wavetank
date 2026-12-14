#!/bin/bash
# usage: loop.sh PY LABEL COUNT  -> runs the new test COUNT times, logs each
SP=$SP
T=$SP/r696/T
PY=$1; LABEL=$2; COUNT=$3
cd $T/repo
for i in $(seq 1 $COUNT); do
  out=$T/logs/loop-$LABEL-$i.log
  TMPDIR=$T/tmp PYTHONPATH=$T/repo/src timeout 150 $PY -m pytest -p no:cacheprovider -q tests/test_parallel.py -k reach_the_limit > $out 2>&1
  rc=$?
  echo "$LABEL run $i rc=$rc $(tail -1 $out) load=$(cut -d' ' -f1 /proc/loadavg)"
done
