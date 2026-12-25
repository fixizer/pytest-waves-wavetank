#!/bin/bash
# put.sh COMMIT ADDRESS...: on the PC. A clean clone at COMMIT from GitHub, copied into DIR/clone of each board, where DIR
# must not be there yet.
set -eu
commit=$1; shift; D=/root/pytest-waves-boards; here=$(dirname "$(readlink -f "$0")")
O="-i $HOME/.ssh/waves -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8"
from=$(mktemp -d "${SCRATCH:?a directory for the clone}/put-XXXX")/clone
git clone -q https://github.com/fixizer/pytest-waves "$from"; git -C "$from" checkout -q --detach "$commit"
[ -z "$(git -C "$from" status --porcelain --ignored)" ]
for a in "$@"; do
  ( ssh $O "root@$a" "[ ! -e $D ] && mkdir $D" || { echo "$a: $D is there already, or no answer: nothing copied"; exit 1; }
    rsync -a -e "ssh $O" "$from/" "root@$a:$D/clone/" && echo "$a: copied, $(ssh $O "root@$a" "cut -c1-7 $D/clone/.git/HEAD; du -sm $D | cut -f1" | tr '\n' ' ')MB" ) &
done; wait
