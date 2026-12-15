#!/bin/bash
# full.sh NAME SIZE [FILL_AFTER]: run inside `unshare -m`.  The record lies on a tmpfs of SIZE (such as 4k) of this
# mount namespace only, so that it cannot be written any more during the part.  With FILL_AFTER=sampler, a filler file
# takes the free pages right after the "this run" line of the control, while the next run takes 30 s, so that the
# sampler's next sample is the write that fails.  Then: what the script did, what is left, the record copied out, and
# the --state form after the tmpfs was made larger (it has to mark the cut line).
SP=$SP
P=$SP/rea6/P; R=/root/pytest-waves-review-records/rea6; PY=$SP/x39/venv/bin/python; NAME=$1; SIZE=$2; FILL=$3
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
T=$R/tiny-$NAME; mkdir -p $T; mount -t tmpfs -o size=$SIZE tmpfs $T || exit 1
t0=$(date +%s.%N); say() { echo "[$(printf %6.2f $(echo "$(date +%s.%N) - $t0" | bc))] $*"; }
mine() { $PY -B -c "
import sys; sys.path.insert(0, '$P/tools')
from common import mine_left, check_dirs
print(mine_left(['$P/repo'], [d for d in check_dirs()]) or 'none')"; }
before=$(ls -d /tmp/*/control 2>/dev/null)
cd $P/repo
if [ "$FILL" = sampler ]; then export NARROW_SLEEP=20; fi
setsid $PY tests/mutation_part.py $T/rec.txt --nice -10 --cores 4-7 -- > $P/out/$NAME-stdout.txt 2>&1 &
script=$!
if [ "$FILL" = sampler ]; then
  until grep -aq " this run: " $T/rec.txt 2>/dev/null; do sleep 0.05; done
  dd if=/dev/zero of=$T/filler bs=4k count=100000 status=none 2>/dev/null
  say "the tmpfs is full after the control's 'this run' line: $(df -k $T | tail -1 | awk '{print $4}') KB free; the record has $(stat -c %s $T/rec.txt) bytes"
fi
for i in $(seq 1 1200); do kill -0 $script 2>/dev/null || break; sleep 0.1; done
wait $script; code=$?
say "the script ended with $code; the record has $(stat -c %s $T/rec.txt) bytes; its last line, without its end: $(tail -c 100 $T/rec.txt | tr '\n' '/')"
say "the output of the script: $(grep -av '^20' $P/out/$NAME-stdout.txt | tail -3 | tr '\n' '/' | cut -c1-300)"
sleep 0.5; say "processes of mine left: $(mine)"
cp $T/rec.txt $R/$NAME-as-cut.txt
rm -f $T/filler; mount -o remount,size=64k $T
$PY tests/mutation_part.py $T/rec.txt --state "after the record filled" > $P/out/$NAME-next.txt 2>&1; say "the --state form with room again: exit $?"
grep -an "the line was cut here" $T/rec.txt | sed "s/^\([0-9]*\):.\{0,40\}.*\(.\{80\}\)$/\1: ...\2/"
cp $T/rec.txt $R/$NAME.txt
umount $T; rmdir $T
after=$(ls -d /tmp/*/control 2>/dev/null)
for d in $after; do case " $before " in *" $d "*) ;; *) dir=$(dirname $d); rm -rf "$dir"; say "removed my check directory $dir";; esac; done
