#!/bin/bash
# scale.sh OUT NICE CORES N...: the whole suite with -n N, one N after the other, as tests/mutation_check.py runs it; the time, the result,
# the highest 1-minute load, the most runnable processes in a sample, the longest tests.
out=$1 nice=$2 cores=$3; shift 3; here=$(dirname "$(readlink -f "$0")"); mkdir -p "$out"
unset CI PYTEST_ADDOPTS PYTEST_XDIST_WORKER TMPDIR TEMP TMP
cd "$here" || exit 9
for n in "$@"; do
  workers=(); [ "$n" -gt 0 ] && workers=(-n "$n")
  tmp=$(mktemp -d /tmp/scale-XXXX); log=$out/n$n.txt; [ -e "$log" ] && log=$out/n$n-$(date +%H%M%S).txt
  ( while sleep 1; do cut -d' ' -f1,4 /proc/loadavg; done > "$log.load" ) & sampler=$!
  start=$(date +%s.%N)
  RUN_TIMES=$log.runs TMPDIR=$tmp PYTHONPATH=$here/src PYTHONDONTWRITEBYTECODE=1 nice -n "$nice" taskset -c "$cores" "$here/../env/bin/python" -m pytest --no-waves -q -p no:cacheprovider --tb=short -rfE --durations=12 "${workers[@]}" tests > "$log" 2>&1; code=$?
  end=$(date +%s.%N); kill $sampler; wait $sampler 2>/dev/null
  echo "$(date +%T) -n $n on $cores nice $nice: exit $code, $(python3 -I -c "print(round($end-$start,1))") s; $(tail -1 "$log"); load at most $(cut -d' ' -f1 "$log.load" | sort -n | tail -1); longest single run $(sort -rn "$log.runs" | head -1 | cut -c1-120); runs over 5 s: $(awk '$1 > 5' "$log.runs" | wc -l) of $(wc -l < "$log.runs"); running at most $(cut -d' ' -f2 "$log.load" | cut -d/ -f1 | sort -n | tail -1)" | tee -a "$out/summary.txt"
  rm -rf "$tmp"
done
