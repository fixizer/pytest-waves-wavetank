#!/bin/bash
# hup-trial.sh CHECK CORES RECORD: a part in a place, in a session of its own, and SIGHUP to its process group after the control
D=$1; setsid --fork --wait "$D/place.sh" "$D" "$2" "$3" -- --part 1/2 > "${3%.txt}.out" 2>&1 &
w=$!; until grep -q "| ok" "$3" 2>/dev/null; do sleep .1; done; sleep 1
for p in $(pgrep -f "^unshare --mount --pid .*$3"); do echo "unshare $p, group $(ps -o pgid= -p "$p"), my own group $(ps -o pgid= -p $$)"; group=$(ps -o pgid= -p "$p" | tr -d ' '); done
[ -n "$group" ] && [ "$group" != "$(ps -o pgid= -p $$ | tr -d ' ')" ] && kill -HUP -- "-$group" && echo "SIGHUP sent to group $group"
wait $w; echo "exit $?"
