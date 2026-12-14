#!/bin/bash
# usage: busy.sh PY LABEL  -> runs the new test 10 times while another test file runs beside it
SP=$SP
T=$SP/r696/T
PY=$1; LABEL=$2
cd $T/repo
mkdir -p $T/tmpbusy
cat > $T/scripts/side-$LABEL.sh <<EOS
#!/bin/bash
cd $T/repo
while true; do
  TMPDIR=$T/tmpbusy PYTHONPATH=$T/repo/src timeout 200 $PY -m pytest -p no:cacheprovider -q tests/test_whole.py > $T/logs/busy-$LABEL-side.log 2>&1
  echo "side file ended rc=\$? \$(tail -1 $T/logs/busy-$LABEL-side.log)" >> $T/logs/busy-$LABEL-side.summary
done
EOS
chmod +x $T/scripts/side-$LABEL.sh
setsid $T/scripts/side-$LABEL.sh &
SIDE=$!
sleep 6
$T/scripts/loop.sh $PY $LABEL 10
# the side loop is the leader of its own process group: end the group by its id
kill -TERM -- -$SIDE 2>/dev/null
sleep 2
kill -KILL -- -$SIDE 2>/dev/null
echo "side group $SIDE ended"
