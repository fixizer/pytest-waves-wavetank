#!/bin/bash
# apart-state.sh CLONE PYTHON RECORD LABEL: the --state form in namespaces of its own, as apart.sh runs a part.
clone=$1 python=$2 record=$3 label=$4; cd "$clone" || exit 9
exec unshare --mount --pid --fork --kill-child=KILL --mount-proc -- /bin/sh -c '
mount -t tmpfs -o size=4g,mode=1777 tmpfs /tmp || exit 9
exec "$@"' sh "$python" tests/mutation_part.py "$record" --state "$label"
