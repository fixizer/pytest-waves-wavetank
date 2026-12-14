#!/bin/bash
# tmpfull.sh: run inside `unshare -m`.  In this mount namespace only, /tmp is a tmpfs that is full; the real /tmp stays
# reachable through a bind mount below my records directory.  Then: which directory Python and the script take as "the
# temporary directory".
R=/root/pytest-waves-review-records/r288
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mkdir -p $R/realtmp && mount --bind /tmp $R/realtmp || exit 1
mount -t tmpfs -o size=4k tmpfs /tmp || exit 1
dd if=/dev/zero of=/tmp/fill bs=1k count=256 2>/dev/null; echo "the /tmp of this namespace: $(df -k /tmp | tail -1 | awk '{print $2 " KB, " $4 " KB free"}'); files: $(ls /tmp | tr '\n' ' ')"
B=$R/realtmp/$SP_BELOW_TMP
PYB=$B/x39/venv/bin/python
echo "tempfile.gettempdir() with TMPDIR, TEMP and TMP unset: $(env -u TMPDIR -u TEMP -u TMP $PYB -c 'import tempfile; print(tempfile.gettempdir())')"
cd $B/r288/P/repo || exit 1
echo "== the --state form"
$PYB tests/mutation_part.py $R/q1-tmp-full.txt --state "with /tmp full" 2>&1 | tail -1 | cut -c1-150; grep -a "temporary directory\|df -h" -A2 $R/q1-tmp-full.txt | cut -c1-120
echo "== a record below /tmp"
$PYB tests/mutation_part.py /tmp/q2-record-in-tmp.txt --state x 2>&1 | tail -1 | cut -c1-200; ls -la /tmp | tail -3
echo "== a part (one STALE entry): where does the check work?"
NARROW_TESTS="tests/test_registration.py" NARROW_ENTRIES=STALE1 NARROW_SLEEP=2 $PYB tests/mutation_part.py $R/q3-part-tmp-full.txt -- > $R/q3-stdout.txt 2>&1 &
sleep 2.5; echo "directories with control/: $(ls -d /tmp/*/control /var/tmp/*/control 2>/dev/null | tr '\n' ' ')"; wait; echo "exit code $?"
grep -a "temporary directory\|Z ok  \|Z FAILED\|this run\|exit code" $R/q3-part-tmp-full.txt | cut -c1-200 | head -8
umount /tmp; umount $R/realtmp; rmdir $R/realtmp
ls -d /var/tmp/*/control 2>/dev/null
