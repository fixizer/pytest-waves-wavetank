#!/bin/bash
cd $SP/x39/repo || exit 1
echo "start $(date -u +%T) load $(cut -d' ' -f1-3 /proc/loadavg) temp $(cat /sys/class/thermal/thermal_zone0/temp)"
s=$(date +%s); $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider 2>&1 | tail -1; echo "plain: $(($(date +%s)-s)) s, load $(cut -d' ' -f1-3 /proc/loadavg) temp $(cat /sys/class/thermal/thermal_zone0/temp)"
s=$(date +%s); nice -n -10 taskset -c 4-7 $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider 2>&1 | tail -1; echo "nice -n -10 taskset -c 4-7: $(($(date +%s)-s)) s, load $(cut -d' ' -f1-3 /proc/loadavg) temp $(cat /sys/class/thermal/thermal_zone0/temp)"
s=$(date +%s); taskset -c 0-3 $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider tests/test_parallel.py 2>&1 | tail -1; echo "test_parallel.py on the slow cores only: $(($(date +%s)-s)) s"
s=$(date +%s); taskset -c 4-7 $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider tests/test_parallel.py 2>&1 | tail -1; echo "test_parallel.py on the fast cores only: $(($(date +%s)-s)) s"
git status --porcelain | wc -l
