#!/bin/bash
# apart.sh CLONE PYTHON RECORD CORES -- ARGUMENT ...: a part of the mutation check in namespaces of its own: it sees no other
# process than its own (a PID namespace with a /proc of its own) and has a /tmp of its own (a tmpfs), so that parts can run side by side.
clone=$1 python=$2 record=$3 cores=$4; shift 5
cd "$clone" || exit 9
exec unshare --mount --pid --fork --kill-child=KILL --mount-proc -- /bin/sh -c '
mount -t tmpfs -o size=4g,mode=1777 tmpfs /tmp || exit 9
exec "$@"' sh "$python" tests/mutation_part.py "$record" --nice "${NICE:--10}" --cores "$cores" -- "$@"
