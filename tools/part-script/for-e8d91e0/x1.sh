#!/bin/bash
# x1.sh, inside `unshare -m`: /tmp a private empty tmpfs (the real one bound below my records directory); the helper's
# conditions with F /tmp, and then what /tmp holds.
R=/root/pytest-waves-review-records/re8
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || { echo "not in a mount namespace of its own"; exit 1; }
mkdir -p $R/realtmp-x && mount --bind /tmp $R/realtmp-x || exit 1
mount -t tmpfs -o size=16m tmpfs /tmp || exit 1
B=$R/realtmp-x$SP_BELOW_TMP
cd $B/re8/P/repo || exit 1
$B/x39/venv/bin/python -B docs/design/part_trials.py conditions /tmp $R/x1-conditions-tmp.txt -- ; echo "exit $?"
echo "the private /tmp holds: $(ls -A /tmp | tr '\n' ' ')(end)"; ls $R/x1-conditions-tmp.txt 2>&1 | tail -c 60
umount /tmp; umount $R/realtmp-x
