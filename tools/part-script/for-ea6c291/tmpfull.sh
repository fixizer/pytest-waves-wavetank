#!/bin/bash
# tmpfull.sh: run inside `unshare -m`.  In this mount namespace only, /tmp is a tmpfs that is full; the real /tmp stays
# reachable through a bind mount below my records directory.  Then (o): the --state form, a record below /tmp, a part,
# and the helper's tempdir.
R=/root/pytest-waves-review-records/rea6
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mkdir -p $R/realtmp && mount --bind /tmp $R/realtmp || exit 1
mount -t tmpfs -o size=4k tmpfs /tmp || exit 1
dd if=/dev/zero of=/tmp/fill bs=1k count=256 2>/dev/null
echo "the /tmp of this namespace: $(df -k /tmp | tail -1 | awk '{print $2 " KB, " $4 " KB free"}')"
B=$R/realtmp/$SP_BELOW_TMP
PYB=$B/x39/venv/bin/python
echo "tempfile.gettempdir() without TMPDIR: $(env -u TMPDIR -u TEMP -u TMP $PYB -c 'import tempfile; print(tempfile.gettempdir())')"
cd $B/rea6/P/repo || exit 1
echo "== (o1) the --state form"
$PYB tests/mutation_part.py $R/o1-state.txt --state "with /tmp full"; echo "exit $?"
grep -a "temporary directory:\|directories of a check" $R/o1-state.txt | tail -2 | cut -c1-160
echo "== (o3) a record below /tmp, and one below /var/tmp"
$PYB tests/mutation_part.py /tmp/o3-record-in-tmp.txt --state x; echo "exit $?"
$PYB tests/mutation_part.py /var/tmp/o3-record-in-var-tmp.txt --state x; echo "exit $?"; ls -la /tmp /var/tmp/o3-record-in-var-tmp.txt 2>&1 | tail -3
echo "== (o2) a part"
$PYB tests/mutation_part.py $R/o2-start.txt --nice -10 --cores 4-7 --; echo "exit $?"
echo "== (o2b) a part with --start-anyway: where does its check work?"
before=$(ls -d /var/tmp/*/control 2>/dev/null)
$PYB tests/mutation_part.py $R/o2b-anyway.txt --start-anyway --nice -10 --cores 4-7 -- > /dev/null 2>&1 &
p=$!; sleep 3; echo "directories with control/ in /var/tmp after 3 s: $(ls -d /var/tmp/*/control 2>/dev/null | tr '\n' ' ')"; wait $p; echo "exit $?"
grep -a "temporary directory\|started with --start-anyway although\|this run" $R/o2b-anyway.txt | cut -c1-200 | head -6
echo "== (o4) the helper's tempdir with $B/rea6/P/faketmp-o"
mkdir -p $B/rea6/P/faketmp-o
$PYB docs/design/part_trials.py tempdir $B/rea6/P/faketmp-o $R/o4-tempdir.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1 &
p=$!; sleep 3; echo "directories with control/ in /var/tmp after 3 s: $(ls -d /var/tmp/*/control 2>/dev/null | tr '\n' ' ')"; wait $p; echo "exit $?"
grep -a "temporary directory:\|start refused\|exit code:" $R/o4-tempdir.txt | cut -c1-200 | head -6
umount /tmp; umount $R/realtmp; rmdir $R/realtmp
after=$(ls -d /var/tmp/*/control 2>/dev/null)
for d in $after; do case " $before " in *" $d "*) ;; *) rm -rf "$(dirname $d)"; echo "removed $(dirname $d)";; esac; done
rm -f /var/tmp/o3-record-in-var-tmp.txt
