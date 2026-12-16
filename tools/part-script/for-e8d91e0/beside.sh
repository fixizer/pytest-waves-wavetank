#!/bin/bash
# A part beside a run of the helper, a run of the helper beside a part, python3.15t, and GIT_DIR/GIT_WORK_TREE.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P; R=/root/pytest-waves-review-records/re8
cd $P/repo || exit 1
[ -e $SP/re8/mine.running ] && { echo "mine.running exists"; exit 1; }
echo "== w4: a stand-in of the helper run by a Python named python3.15t, then a part"
mkdir -p $P/py315t && ln -sf $PY $P/py315t/python3.15t
$P/py315t/python3.15t -B docs/design/part_trials.py standin 40 & s=$!
sleep 1
timeout 120 $PY tests/mutation_part.py $R/w4-python315t-start.txt --nice -10 --cores 4-7 -- > $P/out/w4.out 2>&1; echo "  part beside python3.15t standin $s: exit $?"
grep -a "start refused\|^    [0-9]" $R/w4-python315t-start.txt | cut -c1-200 | sed 's/^/    /'
kill $s; wait $s 2>/dev/null
echo "== f10: a run of the helper (part) beside a running part"
timeout 200 $PY tests/mutation_part.py $R/f10-part.txt --nice -10 --cores 4-7 -- > $P/out/f10-part.out 2>&1 & p=$!
until grep -aq "command: " $R/f10-part.txt 2>/dev/null; do sleep 0.5; done
timeout 120 $PY -B docs/design/part_trials.py part $R/f10-trial.txt --nice -10 --cores 4-7 -- > $P/out/f10-trial.out 2>&1; echo "  helper part beside a part: exit $?"
grep -a "start refused" $R/f10-trial.txt | cut -c1-250 | sed 's/^/    /'
timeout 120 $PY -B docs/design/part_trials.py inject betweenloop $R/f10-inject.txt > $P/out/f10-inject.out 2>&1; echo "  helper inject beside a part: exit $?"
grep -a "start refused" $R/f10-inject.txt | cut -c1-250 | sed 's/^/    /'
wait $p; echo "  the part: exit $?"
echo "== w5: GIT_DIR and GIT_WORK_TREE of a clean clone, my clone with a stray file"
echo x > stray-w5.txt
GIT_DIR=$P/repo2/.git GIT_WORK_TREE=$P/repo2 timeout 120 $PY tests/mutation_part.py $R/w5-gitdir.txt --nice -10 --cores 4-7 -- > $P/out/w5.out 2>&1; echo "  exit $?"
grep -a "commit:\|git status\|stray\|start refused\|variables taken" $R/w5-gitdir.txt | cut -c1-160 | sed 's/^/    /'
rm -f stray-w5.txt; git status --porcelain --untracked-files=all | wc -l
echo "== end"
