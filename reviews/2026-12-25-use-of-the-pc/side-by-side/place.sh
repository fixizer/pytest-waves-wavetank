#!/bin/bash
# place.sh CHECK CORES RECORD -- ARGUMENT ...: a part of the mutation check in a place of its own, as if on a machine of its own:
# its processors (a lock for each), a copy of CHECK/clone and of CHECK/env mounted over their paths, a /proc and a /tmp of its own.
check=$1 cores=$2 record=$3; shift 4
own=$check/places/$cores
for n in $(python3 -I -c 'import sys; print(*[n for part in sys.argv[1].split(",") for a, _, b in [part.partition("-")] for n in range(int(a), int(b or a) + 1)])' "$cores"); do
  exec {lock}> "$check/locks/$n"; flock -n "$lock" || { echo "place.sh: processor $n belongs to another place" >&2; exit 5; }
done
rm -rf "$own" && mkdir -p "$own" && cp -a "$check/clone" "$check/env" "$own/" || exit 5
trap '' HUP
exec unshare --mount --pid --fork --kill-child=KILL --mount-proc -- /bin/sh -c '
mount --bind "$1/clone" "$2/clone" && mount --bind "$1/env" "$2/env" && mount -t tmpfs -o size=4g,mode=1777 tmpfs /tmp && cd "$2/clone" || exit 5
shift 2; exec "$@"' sh "$own" "$check" "$check/env/bin/python" tests/mutation_part.py "$record" --nice "${NICE:--10}" --cores "$cores" -- "$@"
