#!/bin/bash
# nldir.sh: run inside `unshare -m`.  In this mount namespace only, /tmp is an empty tmpfs (the real /tmp stays reachable
# through a bind mount below my records directory) that holds a directory whose name has a newline, with control/ in
# it.  A start is refused, and so is a start with --start-anyway (which starts); then tests/mutation_records.py reads
# the records.  Adapted to e8d91e0 (re8).
R=/root/pytest-waves-review-records/re8
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mount --make-rprivate / || exit 1
mkdir -p $R/realtmp-n && mount --bind /tmp $R/realtmp-n || exit 1
mount -t tmpfs -o size=64m tmpfs /tmp || exit 1
mkdir -p "/tmp/tmpabc
def/control"
B=$R/realtmp-n$SP_BELOW_TMP
PYB=$B/x39/venv/bin/python
cd $B/re8/P/repo || exit 1
echo "== a start"
$PYB tests/mutation_part.py $R/n1-newline-dir.txt --nice -10 --cores 4-7 --; echo "exit $?"
echo "== the record, its lines that are not of a state:"
grep -anv "^    " $R/n1-newline-dir.txt | cut -c1-200
grep -an "directories of a check" $R/n1-newline-dir.txt | cut -c1-200
echo "== tests/mutation_records.py on it"
$PYB -B tests/mutation_records.py --tests 28 $R/n1-newline-dir.txt | head -8; echo "exit ${PIPESTATUS[0]}"
rm -rf "/tmp/tmpabc
def"
umount /tmp; umount $R/realtmp-n; rmdir $R/realtmp-n
