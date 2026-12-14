#!/bin/bash
cd $SP/r696/T/repo
while true; do
  TMPDIR=$SP/r696/T/tmpbusy PYTHONPATH=$SP/r696/T/repo/src timeout 200 $SP/x39/venv/bin/python -m pytest -p no:cacheprovider -q tests/test_whole.py > $SP/r696/T/logs/busy-b390-side.log 2>&1
  echo "side file ended rc=$? $(tail -1 $SP/r696/T/logs/busy-b390-side.log)" >> $SP/r696/T/logs/busy-b390-side.summary
done
