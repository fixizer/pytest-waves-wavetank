#!/bin/bash
# measure.sh "N CORES" ...: one run of the whole suite of DIR/clone for each argument, one after the other, as a part
# of the mutation check runs it (niceness -10, no bytecode), with the load, the heat and the clock of the fast cores.
#   ssh BOARD 'bash -s' -- '"4 4-7"' '"4 4-7"' < measure.sh       (TESTS=... for a trial of this script)
set -u
D=${DIR:-/root/pytest-waves-boards}; out=$D/measure; mkdir -p "$out"; cd "$D/clone" || exit 1
hot() { cat /sys/class/thermal/thermal_zone*/temp 2>/dev/null | sort -n | tail -1 | awk '{printf "%d", $1/1000}'; }
clock() { cat /sys/devices/system/cpu/cpu"$1"/cpufreq/scaling_cur_freq 2>/dev/null | awk '{printf "%d", $1/1000}'; }
disk=$(basename "$(readlink -f "/sys/class/block/$(basename "$(findmnt -no SOURCE /)")/..")")
written() { awk '{print $7}' "/sys/block/$disk/stat" 2>/dev/null || echo 0; }   # sectors of 512 bytes
for a in "$@"; do
  read -r n cores <<< "$a"; first=${cores%%[-,]*}; log=$out/n$n-$cores-$(date +%H%M%S); tmp=$(mktemp -d /tmp/boards-XXXX)
  workers=(-n "$n"); [ "$n" = 0 ] && workers=()
  ( while sleep 3; do echo "$(cut -d' ' -f1 /proc/loadavg) $(hot) $(clock "$first")"; done > "$log.samples" ) & sampler=$!
  before=$(written); start=$(date +%s.%N)
  env -u CI -u PYTEST_ADDOPTS TMPDIR="$tmp" PYTHONDONTWRITEBYTECODE=1 nice -n -10 taskset -c "$cores" "$D/env/bin/python" -m pytest \
    --no-waves -q -p no:cacheprovider --tb=short -rfE --durations=5 "${workers[@]}" ${TESTS:-tests} > "$log.txt" 2>&1; code=$?
  took=$(awk -v a="$start" -v b="$(date +%s.%N)" 'BEGIN{printf "%.1f", b-a}')
  kill $sampler; wait $sampler 2>/dev/null
  slowest=$(grep -m1 -E '^[0-9.]+s (call|setup|teardown)' "$log.txt" | awk '{print $1}')
  echo "$(date +%T) -n $n on $cores: exit $code, $took s; $(tail -1 "$log.txt" | tr -d =); longest test ${slowest:-?}; $(sort -n "$log.samples" | tail -1 | awk '{print "load at most " $1}'); $(sort -k2 -n "$log.samples" | tail -1 | awk '{print $2}') degrees at most; clock $(awk '{print $3}' "$log.samples" | sort -n | awk '{a[NR]=$1} END{print a[int((NR+1)/2)] " MHz in the middle, " a[1] " at least"}'); $(( ($(written) - before) / 2048 )) MB written to $disk" | tee -a "$out/summary.txt"
  rm -rf "$tmp"
done
