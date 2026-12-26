#!/bin/bash
# false.sh up|down NAME ...   false machines on this PC: own processes, own /tmp in memory, own directory of the check at one path
T=${T:?the folder of the trial}; C=$T/check
cmd=$1; shift
for n in "$@"; do
  case $cmd in
  up) [ -d $T/m/$n ] || { mkdir -p $T/m; cp -a $C $T/m/$n; }
      setsid unshare -m -p -f --mount-proc sh -c "mount -t tmpfs tmpfs /tmp && mount --bind $T/m/$n $C && exec sleep infinity" > /dev/null 2>&1 < /dev/null &
      for i in $(seq 50); do u=$(pgrep -f "mount --bind $T/m/$n $C" | head -1); p=$(pgrep -x sleep -P "${u:-0}" 2>/dev/null | head -1); [ -n "$p" ] || p=$(pgrep -P "${u:-0}" 2>/dev/null | head -1); [ -n "$p" ] && [ "$(cat /proc/$p/comm)" = sleep ] && break; sleep 0.1; done
      echo $p > $T/m/$n.pid; echo "$n: $p $(cat /proc/$p/comm)";;
  down) kill -KILL "$(cat $T/m/$n.pid)"; rm -f $T/m/$n.pid; echo "$n: down";;
  esac
done
