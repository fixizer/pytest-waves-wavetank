#!/bin/bash
# The helper's own commands of trials (c), (m), (s): deadlock, blocked pipe and pty, blockmark, output.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P; R=/root/pytest-waves-review-records/re8
cd $P/repo || exit 1
[ -e $SP/re8/mine.running ] && { echo "mine.running exists"; exit 1; }
W="$PY -B $P/tools/wrap.py --"
echo "===== c-deadlock $(date -u +%T)"
timeout 300 $W $PY -B docs/design/part_trials.py deadlock $R/c-deadlock.txt 2>&1 | cut -c1-220; echo "  exit ${PIPESTATUS[0]}"
grep -av "^    \| sample: " $R/c-deadlock.txt | tail -4 | cut -c1-160 | sed 's/^/    /'; grep -a "processes of a check" $R/c-deadlock.txt | tail -1 | cut -c1-100
echo "===== m-blocked-helper: blocked pipe 3 ... part $(date -u +%T)"
timeout 400 $W $PY -B docs/design/part_trials.py blocked pipe 3 $R/m-blocked-helper.txt -- $PY -B docs/design/part_trials.py part $R/m-blocked-helper.txt -- 2>&1 | cut -c1-220
echo "===== s3-blocked-pty: blocked pty 20 ... part $(date -u +%T)"
timeout 400 $W $PY -B docs/design/part_trials.py blocked pty 20 $R/s3-blocked-pty.txt -- $PY -B docs/design/part_trials.py part $R/s3-blocked-pty.txt -- 2>&1 | cut -c1-220
echo "===== s1-blockmark (helper) $(date -u +%T)"
timeout 500 $W unshare -m $PY -B docs/design/part_trials.py blockmark $R/s1-blockmark.txt 2>&1 | cut -c1-200
head -1 $R/s1-blockmark.txt | cut -c1-200
echo "===== output $(date -u +%T)"
for how in pipe pty stopped; do timeout 60 $PY -B docs/design/part_trials.py output $how 2>&1 | cut -c1-250; echo "  exit ${PIPESTATUS[0]}"; done
echo "===== end $(date -u +%T)"
